import pytest
from typing import Any, Dict
from app.models.alert import AlertInput
from app.models.analysis import AnalysisResult, DecisionResult, DraftReport

@pytest.fixture
def raw_storage_alert() -> Dict[str, Any]:
    return {
        "host": "  SRV-DB-01  ",
        "trigger": "Disk space utilization is high on /var/log",
        "severity": "Warning",
        "timestamp": "2026-06-18 10:00:00",
        "details": {"mountpoint": "/var/log", "used_percent": 87.5}
    }

@pytest.fixture
def raw_cpu_alert() -> Dict[str, Any]:
    return {
        "host": "srv-web-02",
        "trigger": "CPU load is high",
        "severity": "average",
        "timestamp": "2026-06-18 10:05:00",
        "details": {"load_average": 5.2}
    }

@pytest.fixture
def raw_memory_alert() -> Dict[str, Any]:
    return {
        "host": "srv-cache-01",
        "trigger": "Out of memory (OOM) or high RAM consumption",
        "severity": "high",
        "timestamp": "2026-06-18 10:10:00"
    }

@pytest.fixture
def raw_network_alert() -> Dict[str, Any]:
    return {
        "host": "router-core-01",
        "trigger": "High packet loss or latency detected",
        "severity": "average",
        "timestamp": "2026-06-18 10:15:00"
    }

@pytest.fixture
def raw_availability_alert() -> Dict[str, Any]:
    return {
        "host": "srv-api-05",
        "trigger": "Host is unreachable (offline)",
        "severity": "disaster",
        "timestamp": "2026-06-18 10:20:00"
    }

@pytest.fixture
def raw_database_alert() -> Dict[str, Any]:
    return {
        "host": "postgres-primary",
        "trigger": "Too many active sql connections",
        "severity": "high",
        "timestamp": "2026-06-18 10:25:00"
    }

@pytest.fixture
def raw_application_alert() -> Dict[str, Any]:
    return {
        "host": "srv-frontend",
        "trigger": "HTTP 500 Internal Server Error rate high",
        "severity": "average",
        "timestamp": "2026-06-18 10:30:00"
    }

@pytest.fixture
def raw_security_alert() -> Dict[str, Any]:
    return {
        "host": "jump-box",
        "trigger": "Brute force login attack detected",
        "severity": "high",
        "timestamp": "2026-06-18 10:35:00"
    }

@pytest.fixture
def raw_monitoring_alert() -> Dict[str, Any]:
    return {
        "host": "zabbix-server",
        "trigger": "Monitoring service queue congestion",
        "severity": "warning",
        "timestamp": "2026-06-18 10:40:00"
    }

@pytest.fixture
def raw_other_alert() -> Dict[str, Any]:
    return {
        "host": "test-host",
        "trigger": "Some unknown trigger message",
        "severity": "info",
        "timestamp": "2026-06-18 10:45:00"
    }

@pytest.fixture
def sample_analysis_result() -> AnalysisResult:
    return AnalysisResult(
        original_alert={
            "host": "srv-db-01",
            "trigger": "Disk space utilization is high on /var/log",
            "severity": "warning",
            "timestamp": "2026-06-18 10:00:00"
        },
        normalized_alert={
            "host": "srv-db-01",
            "trigger": "disk space utilization is high on /var/log",
            "severity": "warning",
            "timestamp": "2026-06-18 10:00:00"
        },
        category="storage",
        correlations=["verificar backups", "verificar crescimento de logs"],
        context={"history": [], "related_alerts": [], "runbook": None, "metrics": {}, "topology": {}},
        decision=DecisionResult(
            risk="medium",
            priority="p3",
            human_approval_required=False,
            recommended_action="Verificar métricas de storage e logs de aplicação. Dicas: verificar backups",
            confidence="medium",
            icon="🟡"
        )
    )
