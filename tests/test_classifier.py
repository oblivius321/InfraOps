import pytest
from app.engine.classifier import classify

@pytest.mark.parametrize(
    "trigger,expected_category",
    [
        # Storage
        ("disk is full", "storage"),
        ("low disk space", "storage"),
        ("storage volume threshold exceeded", "storage"),
        ("volume allocation error", "storage"),
        # CPU
        ("high cpu utilization", "cpu"),
        ("system load average high", "cpu"),
        ("processor temperature warning", "cpu"),
        # Memory
        ("low ram remaining", "memory"),
        ("out of memory warning", "memory"),
        ("swap usage too high", "memory"),
        # Network
        ("net card failure", "network"),
        ("ping response time high", "network"),
        ("packet loss detected", "network"),
        ("network latency check failed", "network"),
        ("bandwidth usage high", "network"),
        ("high packet loss on interface", "network"),
        ("icmp ping loss high", "network"),
        # Availability
        ("host is down", "availability"),
        ("service is unreachable", "availability"),
        ("node offline", "availability"),
        ("resource unavailable", "availability"),
        ("host is unavailable by icmp ping", "availability"),
        ("no data received from host", "availability"),
        ("agent unavailable", "availability"),
        # Database
        ("sql server response sluggish", "database"),
        ("postgres replication delay", "database"),
        ("mysql transaction lock", "database"),
        ("db pool exhaustion", "database"),
        ("database connections full", "database"),
        # Application
        ("app service failure", "application"),
        ("http 500 error", "application"),
        ("null pointer exception", "application"),
        ("compilation error", "application"),
        ("process crash", "application"),
        # Security
        ("auth failure limit exceeded", "security"),
        ("ssh login attempt failure", "security"),
        ("brute force attack on port 22", "security"),
        ("security configuration modified", "security"),
        ("unauthorized access attempt", "security"),
        # Monitoring (maps to other)
        ("monitoring service queue full", "other"),
        ("monitoring agent heartbeat lost", "other"),
        # Other
        ("unknown issue detected", "other"),
        ("", "other"),
    ]
)
def test_classify_categorizes_correctly(trigger, expected_category):
    alert = {"trigger": trigger}
    assert classify(alert) == expected_category
