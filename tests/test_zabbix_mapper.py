import pytest
import os
from fastapi.testclient import TestClient
from app.main import app
from app.integrations.zabbix.mapper import map_zabbix_payload
from app.models.analysis import PipelineResponse

client = TestClient(app)

# -------------------------------------------------------------
# Testes Unitários do Mapper
# -------------------------------------------------------------

def test_mapper_simple_payload():
    payload = {
        "host": "srv-db-01",
        "trigger": "High CPU utilization",
        "severity": "Warning",
        "timestamp": "2026-06-18 10:30:00"
    }
    
    result = map_zabbix_payload(payload)
    
    assert result["host"] == "srv-db-01"
    assert result["trigger"] == "High CPU utilization"
    assert result["severity"] == "Warning"
    assert result["timestamp"] == "2026-06-18 10:30:00"
    assert result["metadata"] == {"source": "zabbix"}

def test_mapper_zabbix_macros():
    payload = {
        "HOST.NAME": "srv-web-02",
        "EVENT.NAME": "Apache service down",
        "TRIGGER.SEVERITY": "Disaster",
        "EVENT.DATE": "2026.06.18",
        "EVENT.TIME": "10:45:00",
        "extra_info": "some text"
    }
    
    result = map_zabbix_payload(payload)
    
    assert result["host"] == "srv-web-02"
    assert result["trigger"] == "Apache service down"
    assert result["severity"] == "Disaster"
    assert result["timestamp"] == "2026.06.18 10:45:00"
    assert result["metadata"] == {
        "source": "zabbix",
        "extra_info": "some text"
    }

def test_mapper_alternative_fields():
    payload = {
        "host_name": "srv-cache",
        "trigger_name": "Redis memory exhaustion",
        "trigger_severity": "High",
        "event_time": "2026-06-18T11:00:00Z"
    }
    
    result = map_zabbix_payload(payload)
    
    assert result["host"] == "srv-cache"
    assert result["trigger"] == "Redis memory exhaustion"
    assert result["severity"] == "High"
    assert result["timestamp"] == "2026-06-18T11:00:00Z"

def test_mapper_date_time_fallback():
    payload = {
        "host": "srv-01",
        "trigger": "cpu",
        "severity": "warning",
        "date": "2026-06-18",
        "time": "12:00:00"
    }
    
    result = map_zabbix_payload(payload)
    assert result["timestamp"] == "2026-06-18 12:00:00"

def test_mapper_preserves_metadata():
    payload = {
        "host": "server-erp",
        "trigger": "Disk full",
        "severity": "High",
        "timestamp": "2026-06-18 10:30:00",
        "event_id": "99999",
        "status": "PROBLEM",
        "operational_data": "Used: 98%",
        "item_name": "Disk space utilization",
        "item_value": "98%",
        "tags": "environment:production"
    }
    
    result = map_zabbix_payload(payload)
    
    assert result["host"] == "server-erp"
    assert result["trigger"] == "Disk full"
    assert result["severity"] == "High"
    assert result["timestamp"] == "2026-06-18 10:30:00"
    assert result["metadata"] == {
        "source": "zabbix",
        "event_id": "99999",
        "status": "PROBLEM",
        "operational_data": "Used: 98%",
        "item_name": "Disk space utilization",
        "item_value": "98%",
        "tags": "environment:production"
    }

def test_mapper_missing_fields_not_breaking():
    # Payload is completely missing host and trigger
    payload = {
        "severity": "High",
        "timestamp": "2026-06-18"
    }
    
    # Should not raise exception
    result = map_zabbix_payload(payload)
    
    assert "host" not in result
    assert "trigger" not in result
    assert result["severity"] == "High"
    assert result["timestamp"] == "2026-06-18"

# -------------------------------------------------------------
# Testes de Integração do Endpoint FastAPI
# -------------------------------------------------------------

def test_webhook_zabbix_endpoint_no_token(monkeypatch):
    # Ensure no token is set in the environment
    monkeypatch.delenv("ZABBIX_WEBHOOK_TOKEN", raising=False)
    
    payload = {
        "host": "srv-erp",
        "trigger": "Memory leak detected",
        "severity": "Average",
        "timestamp": "2026-06-18 11:20:00",
        "event_id": "777"
    }
    
    # Mock OllamaClient to avoid real network call inside pipeline
    from app.clients import OllamaClient
    monkeypatch.setattr(OllamaClient, "generate", lambda self, p: "Polished text")
    
    response = client.post("/webhooks/zabbix", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    PipelineResponse(**data) # Should validate successfully
    
    assert data["analysis_result"]["original_alert"]["host"] == "srv-erp"
    # The normalizer and classifier run
    assert data["analysis_result"]["normalized_alert"]["host"] == "srv-erp"
    assert data["analysis_result"]["category"] == "memory"
    assert data["finished_reports"]["telegram"]["used_llm"] is True
    assert data["finished_reports"]["telegram"]["content"] == "Polished text"

def test_webhook_zabbix_endpoint_with_valid_token(monkeypatch):
    # Set a token in environment
    monkeypatch.setattr(os, "environ", {**os.environ, "ZABBIX_WEBHOOK_TOKEN": "my-secret-token"})
    
    payload = {
        "host": "srv-erp",
        "trigger": "Memory leak detected",
        "severity": "Average",
        "timestamp": "2026-06-18 11:20:00"
    }
    
    # Mock OllamaClient to avoid real network calls
    from app.clients import OllamaClient
    monkeypatch.setattr(OllamaClient, "generate", lambda self, p: "Polished text")
    
    # Call with correct token in header
    headers = {"X-InfraOps-Token": "my-secret-token"}
    response = client.post("/webhooks/zabbix", json=payload, headers=headers)
    assert response.status_code == 200
    assert response.json()["analysis_result"]["category"] == "memory"

def test_webhook_zabbix_endpoint_with_invalid_token(monkeypatch):
    # Set a token in environment
    monkeypatch.setattr(os, "environ", {**os.environ, "ZABBIX_WEBHOOK_TOKEN": "my-secret-token"})
    
    payload = {
        "host": "srv-erp",
        "trigger": "Memory leak",
        "severity": "Average",
        "timestamp": "2026-06-18"
    }
    
    # 1. Test missing header
    response = client.post("/webhooks/zabbix", json=payload)
    assert response.status_code == 401
    assert "Token de autorização inválido ou ausente." in response.json()["detail"]
    
    # 2. Test incorrect header value
    headers = {"X-InfraOps-Token": "wrong-token-value"}
    response = client.post("/webhooks/zabbix", json=payload, headers=headers)
    assert response.status_code == 401
    assert "Token de autorização inválido ou ausente." in response.json()["detail"]

def test_process_endpoint_continues_to_work(monkeypatch):
    # Verify the original /process endpoint is intact and accepts AlertInput models
    payload = {
        "host": "srv-api",
        "trigger": "HTTP 500 error count high",
        "severity": "Average",
        "timestamp": "2026-06-18 11:00:00"
    }
    
    from app.clients import OllamaClient
    monkeypatch.setattr(OllamaClient, "generate", lambda self, p: "Polished process endpoint response")
    
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["analysis_result"]["category"] == "application"
    assert data["finished_reports"]["telegram"]["content"] == "Polished process endpoint response"

def test_webhook_zabbix_fails_validation_error():
    # Send empty payload to zabbix webhook, normalizer will set host to "unknown", validator raises ValidationError (HTTP 400)
    response = client.post("/webhooks/zabbix", json={})
    assert response.status_code == 400
    assert "Campos inválidos" in response.json()["detail"]

def test_webhook_zabbix_unexpected_error(monkeypatch):
    # Simulate ValueError (Unexpected engine failure) in process_alert to verify HTTP 500
    def mock_process_alert(payload):
        raise ValueError("Unexpected database lock")
        
    monkeypatch.setattr("app.main.process_alert", mock_process_alert)
    
    payload = {
        "host": "srv-01",
        "trigger": "test",
        "severity": "info",
        "timestamp": "2026-06-18"
    }
    response = client.post("/webhooks/zabbix", json=payload)
    assert response.status_code == 500
    assert response.json()["detail"] == "Internal server error while processing alert."
    assert "Unexpected database lock" not in response.text


def test_webhook_zabbix_resolved_high_severity_is_recovery(monkeypatch):
    monkeypatch.delenv("ZABBIX_WEBHOOK_TOKEN", raising=False)

    from app.clients import OllamaClient
    from app.clients.exceptions import OllamaConnectionError

    monkeypatch.setattr(
        OllamaClient,
        "generate",
        lambda self, prompt: (_ for _ in ()).throw(
            OllamaConnectionError("offline for deterministic fallback")
        ),
    )

    payload = {
        "host": "srv-file-01",
        "trigger": "Disk space low on C:",
        "severity": "High",
        "timestamp": "2026-06-18 11:00:00",
        "status": "RESOLVED",
    }

    response = client.post("/webhooks/zabbix", json=payload)
    assert response.status_code == 200

    data = response.json()
    analysis = data["analysis_result"]
    assert analysis["category"] == "storage"
    assert analysis["event_lifecycle_status"] == "resolved"
    assert analysis["decision"]["risk"] == "low"
    assert analysis["decision"]["priority"] == "p4"
    assert analysis["decision"]["human_approval_required"] is False
    assert "escalonar" not in analysis["decision"]["recommended_action"].lower()
    assert data["active_channels"] == ["telegram", "api"]
    assert "EVENTO RECUPERADO" in data["draft_reports"]["telegram"]["raw_content"]


def test_webhook_zabbix_problem_high_severity_remains_p1(monkeypatch):
    monkeypatch.delenv("ZABBIX_WEBHOOK_TOKEN", raising=False)

    from app.clients import OllamaClient

    monkeypatch.setattr(OllamaClient, "generate", lambda self, prompt: "Relatório operacional.")

    payload = {
        "host": "srv-file-01",
        "trigger": "Disk space low on C:",
        "severity": "High",
        "timestamp": "2026-06-18 10:30:00",
        "event_status": "PROBLEM",
    }

    response = client.post("/webhooks/zabbix", json=payload)
    assert response.status_code == 200

    analysis = response.json()["analysis_result"]
    assert analysis["event_lifecycle_status"] == "problem"
    assert analysis["decision"]["risk"] == "high"
    assert analysis["decision"]["priority"] == "p1"
    assert analysis["decision"]["human_approval_required"] is True
