import pytest
from app.engine.validator import validate
from app.engine.exceptions import ValidationError

def test_validate_successful_on_valid_payload():
    alert = {
        "host": "srv-01",
        "trigger": "high memory usage",
        "severity": "warning",
        "timestamp": "2026-06-18 10:00:00"
    }
    # Should not raise any exception
    validate(alert)

def test_validate_raises_validation_error_when_missing_required_fields():
    # Empty alert
    with pytest.raises(ValidationError) as exc_info:
        validate({})
    assert "Campos ausentes" in str(exc_info.value)
    assert "host" in str(exc_info.value)
    assert "trigger" in str(exc_info.value)
    assert "severity" in str(exc_info.value)
    assert "timestamp" in str(exc_info.value)

    # Partially missing
    alert = {
        "host": "srv-01",
        "trigger": "disk high"
    }
    with pytest.raises(ValidationError) as exc_info:
        validate(alert)
    assert "Campos ausentes" in str(exc_info.value)
    assert "severity" in str(exc_info.value)
    assert "timestamp" in str(exc_info.value)
    assert "host" not in str(exc_info.value)

def test_validate_raises_validation_error_on_unknown_or_empty_values():
    # Fields exist but are "unknown" or empty
    alert = {
        "host": "unknown",
        "trigger": "",
        "severity": "warning",
        "timestamp": "2026-06-18"
    }
    with pytest.raises(ValidationError) as exc_info:
        validate(alert)
    assert "Campos inválidos ou não informados ('unknown')" in str(exc_info.value)
    assert "host" in str(exc_info.value)
    assert "trigger" in str(exc_info.value)

def test_validate_allows_unknown_or_extra_fields():
    alert = {
        "host": "srv-01",
        "trigger": "disk high",
        "severity": "warning",
        "timestamp": "2026-06-18",
        "extra_field_1": "some-value",
        "extra_field_2": 12345
    }
    # Should not raise any exception
    validate(alert)
