import os
import pytest
from app.engine.pipeline import process_alert

# O teste só roda se a variável de ambiente RUN_OLLAMA_TESTS for igual a "1"
run_ollama_tests = os.getenv("RUN_OLLAMA_TESTS") == "1"

@pytest.mark.ollama
@pytest.mark.skipif(
    not run_ollama_tests,
    reason="RUN_OLLAMA_TESTS env var is not '1'. Skipping real Ollama integration test."
)
def test_ollama_e2e_pipeline_execution():
    alert_payload = {
        "host": "WEB01",
        "trigger": "Disk space low on /dev/sda1",
        "severity": "high",
        "timestamp": "2026-06-18T07:40:00Z"
    }

    # Executa o pipeline real
    result = process_alert(alert_payload)
    
    # Validações gerais da estrutura
    assert "analysis_result" in result
    assert "draft_reports" in result
    assert "finished_reports" in result
    assert "active_channels" in result
    
    finished_reports = result["finished_reports"]
    draft_reports = result["draft_reports"]
    
    # Valida a presença do canal telegram
    assert "telegram" in finished_reports
    
    telegram_rep = finished_reports["telegram"]
    
    # Valida campos obrigatórios do FinishedReport
    assert telegram_rep["channel"] == "telegram"
    assert telegram_rep["content"] != ""
    assert isinstance(telegram_rep["used_llm"], bool)
    assert isinstance(telegram_rep["fallback_used"], bool)
    
    # Validações condicionais baseadas no estado da conexão com o Ollama
    if telegram_rep["used_llm"]:
        # Se utilizou a LLM local
        assert telegram_rep["fallback_used"] is False
        assert telegram_rep["fallback_reason"] is None
        assert telegram_rep["model"] is not None
        assert telegram_rep["generation_time_ms"] is not None
    else:
        # Se falhou e acionou o fallback
        assert telegram_rep["fallback_used"] is True
        assert telegram_rep["fallback_reason"] is not None
        # O conteúdo deve ser o do DraftReport
        draft_content = draft_reports["telegram"]["raw_content"]
        assert telegram_rep["content"] == draft_content
