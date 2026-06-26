from typing import Any, Dict

def classify(alert: Dict[str, Any]) -> str:
    """
    Classifica o tipo de incidente baseado no alerta normalizado.
    
    Categorias possíveis:
    - storage
    - cpu
    - memory
    - network
    - availability
    - database
    - application
    - security
    - other
    """
    trigger = alert.get("trigger", "")

    availability_terms = [
        "unavailable",
        "unreachable",
        "host is down",
        "host down",
        "no data",
        "agent unavailable",
        "offline",
    ]

    if any(term in trigger for term in availability_terms):
        return "availability"
    if any(word in trigger for word in ["disk", "space", "storage", "volume"]):
        return "storage"
    if any(word in trigger for word in ["cpu", "load", "processor"]):
        return "cpu"
    if any(word in trigger for word in ["ram", "memory", "swap"]):
        return "memory"
    if any(word in trigger for word in ["net", "ping", "packet", "latency", "bandwidth"]):
        return "network"
    if any(word in trigger for word in ["sql", "postgres", "mysql", "db", "database"]):
        return "database"
    if any(word in trigger for word in ["app", "500", "exception", "error", "crash"]):
        return "application"
    if any(word in trigger for word in ["auth", "login", "brute", "attack", "security", "unauthorized"]):
        return "security"
        
    return "other"
