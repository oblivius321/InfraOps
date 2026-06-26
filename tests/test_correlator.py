import pytest
from app.engine.correlator import correlate

@pytest.mark.parametrize(
    "category,expected_keywords",
    [
        ("storage", ["backups", "crescimento de logs", "dumps", "arquivos temporários"]),
        ("cpu", ["processos top-consuming", "jobs agendados", "loops infinitos em logs"]),
        ("memory", ["memory leaks", "uso de swap", "limites de container"]),
        ("network", ["rotas e gateways", "firewalls e ACLs", "tráfego anômalo"]),
        ("database", ["slow queries", "conexões ativas/pool", "deadlocks"]),
        ("availability", ["status do hypervisor", "reinicialização recente", "dependências de rede"]),
        ("application", ["histórico recente de mudanças", "painéis gerais de health"]),
        ("security", ["histórico recente de mudanças", "painéis gerais de health"]),
        ("other", ["histórico recente de mudanças", "painéis gerais de health"]),
    ]
)
def test_correlate_returns_expected_actions(category, expected_keywords):
    alert = {"host": "srv-01", "trigger": "test"}
    correlations = correlate(alert, category)
    assert isinstance(correlations, list)
    assert len(correlations) > 0
    # Verify key words are in the correlations
    for kw in expected_keywords:
        assert any(kw in corr for corr in correlations)
