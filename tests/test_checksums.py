import pytest
from app.models.analysis import AnalysisResult, DecisionResult
from tests.fixtures import sample_analysis_result

def test_checksum_same_content_same_hash(sample_analysis_result):
    # Calculate checksums on the first instance
    sample_analysis_result.content_checksum = sample_analysis_result.calculate_content_checksum()
    sample_analysis_result.execution_checksum = sample_analysis_result.calculate_execution_checksum()
    
    # Create second instance with exact same details and ID
    other_result = AnalysisResult(
        original_alert=sample_analysis_result.original_alert,
        normalized_alert=sample_analysis_result.normalized_alert,
        category=sample_analysis_result.category,
        correlations=sample_analysis_result.correlations,
        context=sample_analysis_result.context,
        decision=sample_analysis_result.decision,
        report_id=sample_analysis_result.report_id
    )
    other_result.content_checksum = other_result.calculate_content_checksum()
    other_result.execution_checksum = other_result.calculate_execution_checksum()
    
    assert sample_analysis_result.content_checksum == other_result.content_checksum
    assert sample_analysis_result.execution_checksum == other_result.execution_checksum

def test_checksum_different_report_id_different_execution_hash(sample_analysis_result):
    sample_analysis_result.content_checksum = sample_analysis_result.calculate_content_checksum()
    sample_analysis_result.execution_checksum = sample_analysis_result.calculate_execution_checksum()
    
    # Create another instance with different report ID but same content
    other_result = AnalysisResult(
        original_alert=sample_analysis_result.original_alert,
        normalized_alert=sample_analysis_result.normalized_alert,
        category=sample_analysis_result.category,
        correlations=sample_analysis_result.correlations,
        context=sample_analysis_result.context,
        decision=sample_analysis_result.decision,
        report_id="different-report-id-12345"
    )
    other_result.content_checksum = other_result.calculate_content_checksum()
    other_result.execution_checksum = other_result.calculate_execution_checksum()
    
    # Content checksums should be identical since the technical content is the same
    assert sample_analysis_result.content_checksum == other_result.content_checksum
    # Execution checksums must differ because the report_id differs
    assert sample_analysis_result.execution_checksum != other_result.execution_checksum

def test_checksum_change_technical_content_changes_hash(sample_analysis_result):
    sample_analysis_result.content_checksum = sample_analysis_result.calculate_content_checksum()
    
    # 1. Test change in normalized_alert
    other_result_alert_change = AnalysisResult(
        original_alert=sample_analysis_result.original_alert,
        normalized_alert={**sample_analysis_result.normalized_alert, "severity": "disaster"},
        category=sample_analysis_result.category,
        correlations=sample_analysis_result.correlations,
        context=sample_analysis_result.context,
        decision=sample_analysis_result.decision,
        report_id=sample_analysis_result.report_id
    )
    other_result_alert_change.content_checksum = other_result_alert_change.calculate_content_checksum()
    assert sample_analysis_result.content_checksum != other_result_alert_change.content_checksum
    
    # 2. Test change in decision
    new_decision = DecisionResult(
        risk="high", # changed from medium
        priority="p1",
        human_approval_required=True,
        recommended_action=sample_analysis_result.decision.recommended_action,
        confidence="high",
        icon="⚠️"
    )
    other_result_decision_change = AnalysisResult(
        original_alert=sample_analysis_result.original_alert,
        normalized_alert=sample_analysis_result.normalized_alert,
        category=sample_analysis_result.category,
        correlations=sample_analysis_result.correlations,
        context=sample_analysis_result.context,
        decision=new_decision,
        report_id=sample_analysis_result.report_id
    )
    other_result_decision_change.content_checksum = other_result_decision_change.calculate_content_checksum()
    assert sample_analysis_result.content_checksum != other_result_decision_change.content_checksum

def test_checksum_change_only_report_id_keeps_content_hash_equal(sample_analysis_result):
    sample_analysis_result.content_checksum = sample_analysis_result.calculate_content_checksum()
    
    # Create another instance with ONLY report_id difference
    other_result = AnalysisResult(
        original_alert=sample_analysis_result.original_alert,
        normalized_alert=sample_analysis_result.normalized_alert,
        category=sample_analysis_result.category,
        correlations=sample_analysis_result.correlations,
        context=sample_analysis_result.context,
        decision=sample_analysis_result.decision,
        report_id="some-other-uuid-value"
    )
    other_result.content_checksum = other_result.calculate_content_checksum()
    
    assert sample_analysis_result.content_checksum == other_result.content_checksum


@pytest.mark.parametrize(
    "field,new_value",
    [
        ("category", "database"),
        ("correlations", ["verificar deadlocks"]),
        (
            "context",
            {
                "history": ["incident-123"],
                "related_alerts": [],
                "runbook": None,
                "metrics": {},
                "topology": {},
            },
        ),
    ],
)
def test_checksum_changes_when_deterministic_technical_content_changes(
    sample_analysis_result,
    field,
    new_value,
):
    original_checksum = sample_analysis_result.calculate_content_checksum()
    changed = sample_analysis_result.model_copy(deep=True)
    setattr(changed, field, new_value)

    assert changed.calculate_content_checksum() != original_checksum


def test_checksum_ignores_generated_at(sample_analysis_result):
    original_checksum = sample_analysis_result.calculate_content_checksum()
    changed = sample_analysis_result.model_copy(deep=True)
    changed.generated_at = "2099-01-01T00:00:00Z"

    assert changed.calculate_content_checksum() == original_checksum
