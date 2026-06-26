import pytest
import requests
from app.clients import OllamaClient
from app.clients.exceptions import (
    OllamaClientError,
    OllamaConnectionError,
    OllamaTimeoutError,
    OllamaHTTPError,
    OllamaInvalidResponseError,
    OllamaEmptyResponseError,
)

class MockResponse:
    def __init__(self, json_data, status_code=200, text=""):
        self._json_data = json_data
        self.status_code = status_code
        self.text = text

    def json(self):
        if isinstance(self._json_data, Exception):
            raise self._json_data
        return self._json_data

def test_generate_success(monkeypatch):
    called_url = None
    called_json = None
    called_timeout = None
    called_stream = None

    def mock_post(url, json, timeout, stream):
        nonlocal called_url, called_json, called_timeout, called_stream
        called_url = url
        called_json = json
        called_timeout = timeout
        called_stream = stream
        return MockResponse({"response": "texto final"})

    monkeypatch.setattr(requests, "post", mock_post)

    client = OllamaClient(
        base_url="http://localhost:11434",
        model="infraops-ai",
        timeout=45
    )
    result = client.generate(prompt="hello infraops")

    assert result == "texto final"
    assert called_url == "http://localhost:11434/api/generate"
    assert called_json == {
        "model": "infraops-ai",
        "prompt": "hello infraops",
        "stream": False
    }
    assert called_timeout == 45
    assert called_stream is False

def test_generate_timeout(monkeypatch):
    def mock_post(*args, **kwargs):
        raise requests.exceptions.Timeout("Connection timed out")

    monkeypatch.setattr(requests, "post", mock_post)

    client = OllamaClient()
    with pytest.raises(OllamaTimeoutError) as exc_info:
        client.generate(prompt="test timeout")
    
    assert "Timeout na conexão com o Ollama" in str(exc_info.value)

def test_generate_connection_error(monkeypatch):
    def mock_post(*args, **kwargs):
        raise requests.exceptions.ConnectionError("Failed to connect")

    monkeypatch.setattr(requests, "post", mock_post)

    client = OllamaClient()
    with pytest.raises(OllamaConnectionError) as exc_info:
        client.generate(prompt="test conn error")
    
    assert "Falha ao conectar com o Ollama" in str(exc_info.value)

def test_generate_generic_request_exception(monkeypatch):
    def mock_post(*args, **kwargs):
        raise requests.exceptions.RequestException("Generic request fail")

    monkeypatch.setattr(requests, "post", mock_post)

    client = OllamaClient()
    with pytest.raises(OllamaClientError) as exc_info:
        client.generate(prompt="test generic exception")
        
    assert "Erro na requisição ao Ollama" in str(exc_info.value)

def test_generate_http_error(monkeypatch):
    def mock_post(*args, **kwargs):
        return MockResponse({"error": "internal error"}, status_code=500, text="Internal Server Error")

    monkeypatch.setattr(requests, "post", mock_post)

    client = OllamaClient()
    with pytest.raises(OllamaHTTPError) as exc_info:
        client.generate(prompt="test http error")
        
    assert exc_info.value.status_code == 500
    assert "Erro HTTP do Ollama: 500" in str(exc_info.value)

def test_generate_invalid_json(monkeypatch):
    def mock_post(*args, **kwargs):
        # ValueError is raised when calling json()
        return MockResponse(ValueError("Failed to decode JSON"))

    monkeypatch.setattr(requests, "post", mock_post)

    client = OllamaClient()
    with pytest.raises(OllamaInvalidResponseError) as exc_info:
        client.generate(prompt="test bad json")
        
    assert "JSON inválido retornado pelo Ollama" in str(exc_info.value)

def test_generate_missing_response_field(monkeypatch):
    def mock_post(*args, **kwargs):
        # Missing 'response' field
        return MockResponse({"model": "infraops-ai", "done": True})

    monkeypatch.setattr(requests, "post", mock_post)

    client = OllamaClient()
    with pytest.raises(OllamaInvalidResponseError) as exc_info:
        client.generate(prompt="test missing field")
        
    assert "Campo 'response' ausente" in str(exc_info.value)

def test_generate_empty_response(monkeypatch):
    def mock_post(*args, **kwargs):
        # Empty response string
        return MockResponse({"response": ""})

    monkeypatch.setattr(requests, "post", mock_post)

    client = OllamaClient()
    with pytest.raises(OllamaEmptyResponseError) as exc_info:
        client.generate(prompt="test empty response")
        
    assert "O campo 'response' retornado pelo Ollama está vazio" in str(exc_info.value)
