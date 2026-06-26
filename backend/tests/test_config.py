from app.config import load_settings


def test_ollama_settings_defaults(monkeypatch):
    for name in ("OLLAMA_BASE_URL", "OLLAMA_MODEL", "OLLAMA_TIMEOUT", "LLM_ENABLED"):
        monkeypatch.delenv(name, raising=False)

    settings = load_settings()

    assert settings.ollama_base_url == "http://localhost:11434"
    assert settings.ollama_model == "infraops-ai"
    assert settings.ollama_timeout == 60
    assert settings.llm_enabled is True


def test_ollama_settings_from_environment(monkeypatch):
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://ollama.internal:11434/")
    monkeypatch.setenv("OLLAMA_MODEL", "infraops-test")
    monkeypatch.setenv("OLLAMA_TIMEOUT", "15")
    monkeypatch.setenv("LLM_ENABLED", "false")

    settings = load_settings()

    assert settings.ollama_base_url == "http://ollama.internal:11434/"
    assert settings.ollama_model == "infraops-test"
    assert settings.ollama_timeout == 15
    assert settings.llm_enabled is False


def test_invalid_ollama_timeout_uses_default(monkeypatch):
    monkeypatch.setenv("OLLAMA_TIMEOUT", "not-a-number")

    assert load_settings().ollama_timeout == 60
