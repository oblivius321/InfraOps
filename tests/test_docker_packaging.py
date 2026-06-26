from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_required_docker_files_exist():
    for filename in ("Dockerfile", "docker-compose.yml", ".dockerignore", ".env.example"):
        assert (ROOT / filename).is_file()


def test_dockerfile_runs_production_uvicorn_as_non_root():
    content = (ROOT / "Dockerfile").read_text(encoding="utf-8")

    assert "FROM python:3.13-slim" in content
    assert "USER infraops" in content
    assert 'EXPOSE 8000' in content
    assert '"uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"' in content
    assert "--reload" not in content


def test_compose_defines_api_port_network_and_healthcheck():
    content = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")

    assert "infraops-api:" in content
    assert "container_name: infraops-api" in content
    assert '- "8000:8000"' in content
    assert "restart: unless-stopped" in content
    assert "infraops-net:" in content
    assert "http://localhost:8000/health" in content
    assert "env_file:" in content
    assert "- .env" in content


def test_env_example_has_expected_settings_without_secret():
    content = (ROOT / ".env.example").read_text(encoding="utf-8")

    for name in (
        "APP_ENV",
        "LOG_LEVEL",
        "OLLAMA_BASE_URL",
        "OLLAMA_MODEL",
        "OLLAMA_TIMEOUT",
        "LLM_ENABLED",
        "ZABBIX_WEBHOOK_TOKEN",
    ):
        assert f"{name}=" in content

    token_line = next(
        line for line in content.splitlines() if line.startswith("ZABBIX_WEBHOOK_TOKEN=")
    )
    assert token_line == "ZABBIX_WEBHOOK_TOKEN="


def test_dockerignore_excludes_runtime_secrets_and_test_artifacts():
    content = (ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines()

    assert ".env" in content
    assert ".coverage" in content
    assert "htmlcov/" in content
    assert ".git/" in content
