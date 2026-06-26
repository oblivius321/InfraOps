from typing import Any, Dict, List

def correlate(alert: Dict[str, Any], category: str) -> List[str]:
    """
    Correlaciona o incidente com possíveis verificações baseadas em regras (sem APIs).
    """
    correlations = []
    
    if category == "storage":
        correlations = [
            "verificar backups",
            "verificar crescimento de logs",
            "verificar dumps",
            "verificar arquivos temporários"
        ]
    elif category == "cpu":
        correlations = [
            "verificar processos top-consuming",
            "verificar jobs agendados",
            "verificar loops infinitos em logs"
        ]
    elif category == "memory":
        correlations = [
            "verificar memory leaks na aplicação",
            "verificar uso de swap",
            "verificar limites de container (OOM)"
        ]
    elif category == "network":
        correlations = [
            "verificar rotas e gateways",
            "verificar firewalls e ACLs",
            "verificar tráfego anômalo (DDoS)"
        ]
    elif category == "database":
        correlations = [
            "verificar slow queries",
            "verificar conexões ativas/pool",
            "verificar deadlocks"
        ]
    elif category == "availability":
        correlations = [
            "verificar status do hypervisor/cloud provider",
            "verificar reinicialização recente",
            "verificar dependências de rede"
        ]
    else:
        correlations = [
            "verificar histórico recente de mudanças (deployments)",
            "verificar painéis gerais de health"
        ]
        
    return correlations
