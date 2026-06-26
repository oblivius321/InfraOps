import pytest
import copy
from fastapi.testclient import TestClient
from app.main import app
from app.engine.pipeline import process_alert
from app.models.analysis import PipelineResponse, AnalysisResult
from app.engine.policy import evaluate_channels
from app.engine.presentation.engine import generate_drafts
from app.engine.prompt_builder import build_prompt
from tests.fixtures import raw_storage_alert, raw_availability_alert, raw_other_alert

client = TestClient(app)

def test_health_check_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "engine": "running"}

def test_pipeline_e2e_critical_alert(raw_availability_alert, monkeypatch):
    from app.clients import OllamaClient
    from app.clients.exceptions import OllamaConnectionError
    
    def mock_generate(self, prompt):
        raise OllamaConnectionError("Offline status simulated")
        
    monkeypatch.setattr(OllamaClient, "generate", mock_generate)

    # Tests a critical availability alert end-to-end via FastAPI client
    response = client.post("/process", json=raw_availability_alert)
    assert response.status_code == 200
    
    data = response.json()
    # Validate against Pydantic schema
    pipeline_resp = PipelineResponse(**data)
    
    # Verify stages executed properly
    assert pipeline_resp.analysis_result.category == "availability"
    assert pipeline_resp.analysis_result.decision.risk == "critical"
    assert pipeline_resp.analysis_result.decision.priority == "p1"
    assert pipeline_resp.analysis_result.decision.human_approval_required is True
    
    # Critical risk triggers all 5 channels
    assert set(pipeline_resp.active_channels) == {"telegram", "teams", "pdf", "dashboard", "api"}
    assert len(pipeline_resp.draft_reports) == 5
    assert len(pipeline_resp.llm_prompts) == 5
    assert len(pipeline_resp.finished_reports) == 5
    
    for channel in pipeline_resp.active_channels:
        assert channel in pipeline_resp.draft_reports
        assert channel in pipeline_resp.llm_prompts
        assert pipeline_resp.draft_reports[channel].target_channel == channel
        assert "START DRAFT REPORT" in pipeline_resp.llm_prompts[channel]
        
        # Verify fallback was used because Ollama is offline
        report = pipeline_resp.finished_reports[channel]
        assert report.channel == channel
        assert report.fallback_used is True
        assert report.used_llm is False
        assert report.content == pipeline_resp.draft_reports[channel].raw_content

def test_pipeline_e2e_low_alert(raw_other_alert, monkeypatch):
    from app.clients import OllamaClient
    from app.clients.exceptions import OllamaConnectionError
    
    def mock_generate(self, prompt):
        raise OllamaConnectionError("Offline status simulated")
        
    monkeypatch.setattr(OllamaClient, "generate", mock_generate)

    # Tests a low alert end-to-end
    response = client.post("/process", json=raw_other_alert)
    assert response.status_code == 200
    
    data = response.json()
    pipeline_resp = PipelineResponse(**data)
    
    assert pipeline_resp.analysis_result.category == "other"
    assert pipeline_resp.analysis_result.decision.risk == "low"
    assert pipeline_resp.analysis_result.decision.priority == "p4"
    assert pipeline_resp.analysis_result.decision.human_approval_required is False
    
    # Low risk triggers only telegram and api
    assert set(pipeline_resp.active_channels) == {"telegram", "api"}
    assert len(pipeline_resp.draft_reports) == 2
    assert len(pipeline_resp.llm_prompts) == 2
    assert len(pipeline_resp.finished_reports) == 2

    for channel in pipeline_resp.active_channels:
        report = pipeline_resp.finished_reports[channel]
        assert report.channel == channel
        assert report.fallback_used is True
        assert report.used_llm is False
        assert report.content == pipeline_resp.draft_reports[channel].raw_content


def test_pipeline_e2e_success_with_llm(raw_storage_alert, monkeypatch):
    from app.clients import OllamaClient
    # Mock OllamaClient.generate to succeed
    def mock_generate(self, prompt):
        return f"Polished LLM output for prompt of len {len(prompt)}"
        
    monkeypatch.setattr(OllamaClient, "generate", mock_generate)
    
    response = client.post("/process", json=raw_storage_alert)
    assert response.status_code == 200
    
    data = response.json()
    pipeline_resp = PipelineResponse(**data)
    
    # Storage warning is medium risk -> telegram, dashboard, api
    assert set(pipeline_resp.active_channels) == {"telegram", "dashboard", "api"}
    assert len(pipeline_resp.finished_reports) == 3
    
    for channel in pipeline_resp.active_channels:
        report = pipeline_resp.finished_reports[channel]
        assert report.channel == channel
        assert report.used_llm is True
        assert report.fallback_used is False
        assert "Polished LLM output" in report.content
        assert report.generation_time_ms is not None


def test_pipeline_validation_error_flow():
    # Send alert missing host
    invalid_alert = {
        "trigger": "disk space high",
        "severity": "warning",
        "timestamp": "2026-06-18"
    }
    response = client.post("/process", json=invalid_alert)
    assert response.status_code == 400
    assert "Campos inválidos ou não informados ('unknown'): host" in response.json()["detail"]

def test_pipeline_internal_error_flow(monkeypatch):
    # Mock process_alert to raise a generic Exception to trigger the 500 handler in main.py
    def mock_process_alert(alert_data):
        raise ValueError("unexpected pipeline error")
        
    monkeypatch.setattr("app.main.process_alert", mock_process_alert)
    
    valid_alert = {
        "host": "srv-01",
        "trigger": "disk space high",
        "severity": "warning",
        "timestamp": "2026-06-18"
    }
    response = client.post("/process", json=valid_alert)
    assert response.status_code == 500
    assert response.json()["detail"] == "Internal server error while processing alert."
    assert "unexpected pipeline error" not in response.text


def test_pipeline_immutability_audit(raw_storage_alert):
    # Audit that downstream functions never mutate the AnalysisResult or original alert
    alert_copy = copy.deepcopy(raw_storage_alert)
    
    # Run pipeline orchestration manually
    result_dict = process_alert(raw_storage_alert)
    
    # Assert original alert was not modified in place
    assert raw_storage_alert == alert_copy
    
    # Load the AnalysisResult model
    analysis = AnalysisResult(**result_dict["analysis_result"])
    analysis_before = copy.deepcopy(analysis)
    
    # 1. Run Policy Engine
    active_channels = evaluate_channels(analysis)
    assert analysis == analysis_before
    
    # 2. Run Presentation Engine
    drafts = generate_drafts(analysis, active_channels)
    assert analysis == analysis_before
    
    # 3. Run Prompt Builder
    for channel, draft in drafts.items():
        draft_before = copy.deepcopy(draft)
        prompt = build_prompt(draft)
        # Check that PromptBuilder did not change draft
        assert draft == draft_before
        
    # Final check on analysis model
    assert analysis == analysis_before
