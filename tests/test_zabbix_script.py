import os
import sys
import json
from unittest.mock import MagicMock
import pytest
import requests
from scripts.test_zabbix_webhook import main

# -------------------------------------------------------------
# Testes dos Arquivos JSON de Exemplo
# -------------------------------------------------------------

PAYLOAD_FILES = [
    "problem_disk.json",
    "problem_cpu.json",
    "problem_memory.json",
    "problem_unavailable.json",
    "problem_database.json",
    "resolved_disk.json"
]

@pytest.fixture
def payloads_dir():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts", "sample_zabbix_payloads"))

def test_payload_files_exist(payloads_dir):
    for filename in PAYLOAD_FILES:
        filepath = os.path.join(payloads_dir, filename)
        assert os.path.exists(filepath), f"Arquivo de payload {filename} não encontrado em {filepath}"

def test_payload_files_valid_json(payloads_dir):
    for filename in PAYLOAD_FILES:
        filepath = os.path.join(payloads_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            assert isinstance(data, dict), f"Payload {filename} não é um objeto JSON válido"

def test_payload_files_contain_minimal_keys(payloads_dir):
    for filename in PAYLOAD_FILES:
        filepath = os.path.join(payloads_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            
            # 1. Verifica host
            has_host = "host" in data or "host_name" in data or "HOST.NAME" in data
            assert has_host, f"Payload {filename} não contém um campo de host válido"
            
            # 2. Verifica trigger ou nome do evento
            has_trigger = any(k in data for k in ["trigger", "trigger_name", "event_name", "EVENT.NAME", "TRIGGER.NAME"])
            assert has_trigger, f"Payload {filename} não contém um campo de trigger/evento válido"
            
            # 3. Verifica severity
            has_severity = any(k in data for k in ["severity", "trigger_severity", "TRIGGER.SEVERITY"])
            assert has_severity, f"Payload {filename} não contém um campo de severity válido"

            # 4. Verifica timestamp aceito pelo pipeline
            has_timestamp = (
                "timestamp" in data
                or "event_time" in data
                or ("date" in data and "time" in data)
                or ("EVENT.DATE" in data and "EVENT.TIME" in data)
            )
            assert has_timestamp, f"Payload {filename} não contém timestamp válido"

# -------------------------------------------------------------
# Testes do Script CLI (test_zabbix_webhook.py)
# -------------------------------------------------------------

def test_script_success_flow(monkeypatch, payloads_dir):
    mock_post = MagicMock()
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "analysis_result": {
            "category": "cpu",
            "normalized_alert": {"host": "test-host", "trigger": "test-trigger"},
            "decision": {"risk": "medium", "icon": "🟡"}
        },
        "active_channels": ["telegram"],
        "finished_reports": {
            "telegram": {"used_llm": True, "fallback_used": False, "generation_time_ms": 150, "content": "Polished output"}
        }
    }
    mock_post.return_value = mock_response
    monkeypatch.setattr(requests, "post", mock_post)
    
    filepath = os.path.join(payloads_dir, "problem_cpu.json")
    
    # Mock sys.argv
    monkeypatch.setattr(sys, "argv", [
        "test_zabbix_webhook.py",
        filepath,
        "--url", "http://custom-url:9000/webhooks/zabbix",
        "--token", "my-secret-token"
    ])
    
    with pytest.raises(SystemExit) as exc:
        main()
        
    assert exc.value.code == 0
    
    mock_post.assert_called_once()
    args, kwargs = mock_post.call_args
    assert args[0] == "http://custom-url:9000/webhooks/zabbix"
    assert kwargs["headers"]["X-InfraOps-Token"] == "my-secret-token"

def test_script_success_flow_full_json(monkeypatch, payloads_dir):
    mock_post = MagicMock()
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"status": "ok"}
    mock_post.return_value = mock_response
    monkeypatch.setattr(requests, "post", mock_post)
    
    filepath = os.path.join(payloads_dir, "problem_cpu.json")
    
    # Mock sys.argv
    monkeypatch.setattr(sys, "argv", [
        "test_zabbix_webhook.py",
        filepath,
        "--full"
    ])
    
    with pytest.raises(SystemExit) as exc:
        main()
        
    assert exc.value.code == 0

def test_script_file_not_found(monkeypatch):
    monkeypatch.setattr(sys, "argv", [
        "test_zabbix_webhook.py",
        "non_existent_file.json"
    ])
    
    with pytest.raises(SystemExit) as exc:
        main()
        
    assert exc.value.code == 1

def test_script_connection_error(monkeypatch, payloads_dir):
    def mock_post_raise(*args, **kwargs):
        raise requests.exceptions.ConnectionError("Connection refused")
        
    monkeypatch.setattr(requests, "post", mock_post_raise)
    filepath = os.path.join(payloads_dir, "problem_cpu.json")
    
    monkeypatch.setattr(sys, "argv", [
        "test_zabbix_webhook.py",
        filepath
    ])
    
    with pytest.raises(SystemExit) as exc:
        main()
        
    assert exc.value.code == 1

def test_script_request_exception(monkeypatch, payloads_dir):
    def mock_post_raise(*args, **kwargs):
        raise requests.exceptions.RequestException("Generic request error")
        
    monkeypatch.setattr(requests, "post", mock_post_raise)
    filepath = os.path.join(payloads_dir, "problem_cpu.json")
    
    monkeypatch.setattr(sys, "argv", [
        "test_zabbix_webhook.py",
        filepath
    ])
    
    with pytest.raises(SystemExit) as exc:
        main()
        
    assert exc.value.code == 1

def test_script_http_error_code(monkeypatch, payloads_dir):
    mock_post = MagicMock()
    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_response.text = "Unauthorized"
    mock_post.return_value = mock_response
    monkeypatch.setattr(requests, "post", mock_post)
    
    filepath = os.path.join(payloads_dir, "problem_cpu.json")
    monkeypatch.setattr(sys, "argv", [
        "test_zabbix_webhook.py",
        filepath
    ])
    
    with pytest.raises(SystemExit) as exc:
        main()
        
    assert exc.value.code == 1

def test_script_invalid_json_response(monkeypatch, payloads_dir):
    mock_post = MagicMock()
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.side_value = ValueError("Cannot decode JSON")
    mock_response.json.side_effect = ValueError("Cannot decode JSON")
    mock_post.return_value = mock_response
    monkeypatch.setattr(requests, "post", mock_post)
    
    filepath = os.path.join(payloads_dir, "problem_cpu.json")
    monkeypatch.setattr(sys, "argv", [
        "test_zabbix_webhook.py",
        filepath
    ])
    
    with pytest.raises(SystemExit) as exc:
        main()
        
    assert exc.value.code == 1
