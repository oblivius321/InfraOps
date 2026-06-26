import pytest
from app.models.analysis import DraftReport
from app.engine.presentation.engine import generate_drafts
from app.engine.presentation.renderers import telegram, teams, dashboard, pdf, api
from tests.fixtures import sample_analysis_result

def test_telegram_renderer(sample_analysis_result):
    draft = telegram.render(sample_analysis_result)
    assert isinstance(draft, DraftReport)
    assert draft.target_channel == "telegram"
    assert "ALERTA DE PRIORIDADE P3" in draft.raw_content
    assert "srv-db-01" in draft.raw_content
    assert draft.risk == sample_analysis_result.decision.risk
    assert draft.icon == sample_analysis_result.decision.icon
    assert len(draft.sections) == 3

def test_teams_renderer(sample_analysis_result):
    draft = teams.render(sample_analysis_result)
    assert isinstance(draft, DraftReport)
    assert draft.target_channel == "teams"
    assert "### 🟡 Incident Alert: P3 - STORAGE" in draft.raw_content
    assert "* verificar backups" in draft.raw_content
    assert draft.risk == sample_analysis_result.decision.risk
    assert len(draft.sections) == 3

def test_dashboard_renderer(sample_analysis_result):
    draft = dashboard.render(sample_analysis_result)
    assert isinstance(draft, DraftReport)
    assert draft.target_channel == "dashboard"
    assert "INCIDENT REPORT" in draft.raw_content
    assert "Risk: MEDIUM" in draft.raw_content
    # Dashboard should contain raw metadata
    assert draft.sections[0]["name"] == "metadata"
    assert draft.sections[0]["content"]["host"] == "srv-db-01"
    assert draft.sections[0]["content"]["risk"] == "medium"

def test_pdf_renderer(sample_analysis_result):
    draft = pdf.render(sample_analysis_result)
    assert isinstance(draft, DraftReport)
    assert draft.target_channel == "pdf"
    assert "# INFRAOPS TECHNICAL ANALYSIS REPORT" in draft.raw_content
    assert "## 1. Executive Summary" in draft.raw_content
    assert "## 2. Risk and Decision Assessment" in draft.raw_content
    assert "## 3. Evidence and Context" in draft.raw_content
    assert "## 4. Recommended Actions" in draft.raw_content
    assert "1. Verificar backups" in draft.raw_content
    assert draft.risk == sample_analysis_result.decision.risk
    assert len(draft.sections) == 4

def test_api_renderer(sample_analysis_result):
    draft = api.render(sample_analysis_result)
    assert isinstance(draft, DraftReport)
    assert draft.target_channel == "api"
    assert "API JSON Output" in draft.title
    assert "payload" in draft.sections[0]["name"]
    # Verify raw content is loadable as JSON
    import json
    parsed_json = json.loads(draft.raw_content)
    assert parsed_json["category"] == "storage"
    assert parsed_json["normalized_alert"]["host"] == "srv-db-01"

def test_generate_drafts_orchestrator(sample_analysis_result):
    channels = ["telegram", "dashboard", "nonexistent"]
    drafts = generate_drafts(sample_analysis_result, channels)
    
    assert len(drafts) == 2
    assert "telegram" in drafts
    assert "dashboard" in drafts
    assert "nonexistent" not in drafts
    assert isinstance(drafts["telegram"], DraftReport)
    assert isinstance(drafts["dashboard"], DraftReport)
