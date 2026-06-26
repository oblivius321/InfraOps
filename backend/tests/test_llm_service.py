import pytest
import copy
from app.services import LLMService
from app.clients import OllamaClient
from app.clients.exceptions import OllamaTimeoutError, OllamaClientError
from app.models.analysis import DraftReport, FinishedReport
from tests.fixtures import sample_analysis_result

class FakeOllamaClient:
    def __init__(self, responses=None, exceptions=None, model="infraops-ai-mocked"):
        self.responses = responses or {}
        self.exceptions = exceptions or {}
        self.model = model
        self.calls = []

    def generate(self, prompt: str) -> str:
        self.calls.append(prompt)
        
        # Check if any exception triggers match
        for trigger, exc in self.exceptions.items():
            if trigger in prompt:
                raise exc
                
        # Return matched response or a default
        for trigger, resp in self.responses.items():
            if trigger in prompt:
                return resp
                
        return "default LLM response"

@pytest.fixture
def base_drafts():
    return {
        "telegram": DraftReport(
            title="Telegram Notification",
            summary="incident sum",
            risk="medium",
            icon="🟡",
            sections=[],
            target_channel="telegram",
            raw_content="Raw telegram message fallback"
        ),
        "teams": DraftReport(
            title="Teams Card",
            summary="incident sum",
            risk="medium",
            icon="🟡",
            sections=[],
            target_channel="teams",
            raw_content="Raw teams message fallback"
        )
    }

def test_generate_reports_success_all_channels(base_drafts):
    responses = {
        "prompt_telegram": "Polished Telegram output from LLM",
        "prompt_teams": "Polished Teams output from LLM"
    }
    fake_client = FakeOllamaClient(responses=responses)
    service = LLMService(fake_client)

    prompts = {
        "telegram": "prompt_telegram_content",
        "teams": "prompt_teams_content"
    }

    result = service.generate_reports(prompts, base_drafts)

    assert len(result) == 2
    assert "telegram" in result
    assert "teams" in result

    # Check Telegram result
    telegram_rep = result["telegram"]
    assert isinstance(telegram_rep, FinishedReport)
    assert telegram_rep.channel == "telegram"
    assert telegram_rep.content == "Polished Telegram output from LLM"
    assert telegram_rep.used_llm is True
    assert telegram_rep.fallback_used is False
    assert telegram_rep.fallback_reason is None
    assert telegram_rep.model == "infraops-ai-mocked"
    assert telegram_rep.generation_time_ms is not None
    assert telegram_rep.generation_time_ms >= 0

    # Check Teams result
    teams_rep = result["teams"]
    assert teams_rep.channel == "teams"
    assert teams_rep.content == "Polished Teams output from LLM"
    assert teams_rep.used_llm is True
    assert teams_rep.fallback_used is False
    assert teams_rep.generation_time_ms is not None

def test_generate_reports_fallback_on_timeout(base_drafts):
    exceptions = {
        "prompt_telegram": OllamaTimeoutError("Request timed out after 60s")
    }
    fake_client = FakeOllamaClient(exceptions=exceptions)
    service = LLMService(fake_client)

    prompts = {
        "telegram": "prompt_telegram_content"
    }

    result = service.generate_reports(prompts, base_drafts)

    assert len(result) == 1
    report = result["telegram"]
    assert report.channel == "telegram"
    # content should match raw_content of the draft
    assert report.content == "Raw telegram message fallback"
    assert report.used_llm is False
    assert report.fallback_used is True
    assert "OllamaTimeoutError" in report.fallback_reason
    assert report.model == "infraops-ai-mocked"
    assert report.generation_time_ms is not None

def test_generate_reports_fallback_on_generic_client_error(base_drafts):
    exceptions = {
        "prompt_telegram": OllamaClientError("Unexpected API failure")
    }
    fake_client = FakeOllamaClient(exceptions=exceptions)
    service = LLMService(fake_client)

    prompts = {
        "telegram": "prompt_telegram_content"
    }

    result = service.generate_reports(prompts, base_drafts)

    assert len(result) == 1
    report = result["telegram"]
    assert report.content == "Raw telegram message fallback"
    assert report.used_llm is False
    assert report.fallback_used is True
    assert "OllamaClientError" in report.fallback_reason

def test_generate_reports_fallback_missing_draft(base_drafts):
    exceptions = {
        "telegram": OllamaTimeoutError("Connection timed out")
    }
    fake_client = FakeOllamaClient(exceptions=exceptions)
    service = LLMService(fake_client)

    prompts = {
        "telegram": "telegram_prompt"
    }
    # Empty fallback reports
    result = service.generate_reports(prompts, {})

    assert len(result) == 1
    report = result["telegram"]
    assert report.content == "Relatório indisponível: falha na LLM e fallback não encontrado."
    assert report.used_llm is False
    assert report.fallback_used is True
    assert "DraftReport not found" in report.fallback_reason

def test_generate_reports_partial_generation(base_drafts):
    # Telegram succeeds, Teams fails with timeout
    responses = {
        "prompt_telegram": "Polished Telegram output"
    }
    exceptions = {
        "prompt_teams": OllamaTimeoutError("Connection timed out")
    }
    fake_client = FakeOllamaClient(responses=responses, exceptions=exceptions)
    service = LLMService(fake_client)

    prompts = {
        "telegram": "prompt_telegram_content",
        "teams": "prompt_teams_content"
    }

    result = service.generate_reports(prompts, base_drafts)

    assert len(result) == 2
    assert result["telegram"].used_llm is True
    assert result["telegram"].content == "Polished Telegram output"
    assert result["teams"].used_llm is False
    assert result["teams"].fallback_used is True
    assert result["teams"].content == "Raw teams message fallback"

def test_generate_reports_no_prompts(base_drafts):
    fake_client = FakeOllamaClient()
    service = LLMService(fake_client)

    result = service.generate_reports({}, base_drafts)
    assert result == {}

def test_generate_reports_does_not_alter_draft_report(base_drafts):
    exceptions = {
        "prompt_telegram": OllamaTimeoutError("Connection timed out")
    }
    fake_client = FakeOllamaClient(exceptions=exceptions)
    service = LLMService(fake_client)

    prompts = {
        "telegram": "prompt_telegram_content"
    }

    draft_copy = copy.deepcopy(base_drafts)
    
    # Run service
    service.generate_reports(prompts, base_drafts)
    
    # Assert base_drafts is not mutated
    assert base_drafts == draft_copy

def test_generate_reports_does_not_alter_original_prompts(base_drafts):
    fake_client = FakeOllamaClient()
    service = LLMService(fake_client)

    prompts = {
        "telegram": "prompt_telegram_content",
        "teams": "prompt_teams_content"
    }
    
    prompts_copy = copy.deepcopy(prompts)
    
    # Run service
    service.generate_reports(prompts, base_drafts)
    
    # Assert prompts dictionary is not mutated
    assert prompts == prompts_copy


def test_generate_reports_uses_fallback_when_llm_guard_rejects(
    base_drafts,
    sample_analysis_result,
):
    sample_analysis_result.event_lifecycle_status = "problem"
    fake_client = FakeOllamaClient(
        responses={"prompt_telegram": "Risco: LOW. O incidente foi resolvido."}
    )
    service = LLMService(fake_client)

    result = service.generate_reports(
        {"telegram": "prompt_telegram_content"},
        base_drafts,
        analysis_result=sample_analysis_result,
    )

    report = result["telegram"]
    assert report.used_llm is False
    assert report.fallback_used is True
    assert report.content == base_drafts["telegram"].raw_content
    assert "LLMGuardValidationError" in report.fallback_reason


def test_generate_reports_when_llm_is_disabled_does_not_call_client(base_drafts):
    fake_client = FakeOllamaClient()
    service = LLMService(fake_client, enabled=False)

    result = service.generate_reports(
        {"telegram": "prompt_telegram_content"},
        base_drafts,
    )

    assert fake_client.calls == []
    assert result["telegram"].fallback_used is True
    assert result["telegram"].used_llm is False
    assert "LLMDisabled" in result["telegram"].fallback_reason
