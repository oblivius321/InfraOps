from typing import Any, Dict, List

def build_context(alert: Dict[str, Any], category: str, correlations: List[str]) -> Dict[str, Any]:
    """
    Enriquece o contexto do alerta preparando uma estrutura padronizada.
    
    TODO: Integração com Zabbix (history/metrics)
    TODO: Integração com Grafana (métricas avançadas/dashboards)
    TODO: Integração com PostgreSQL (CMDB/topology)
    TODO: Integração com ChromaDB (runbooks/historico similar)
    """
    
    context = {
        "history": [], # TODO: Buscar no Zabbix/PostgreSQL
        "related_alerts": [], # TODO: Buscar no Zabbix
        "runbook": None, # TODO: Buscar no ChromaDB
        "metrics": {}, # TODO: Buscar no Grafana/Zabbix
        "topology": {} # TODO: Buscar no PostgreSQL/CMDB
    }
    
    return context
