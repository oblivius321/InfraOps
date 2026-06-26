from typing import Any, Dict

def normalize(alert: Dict[str, Any]) -> Dict[str, Any]:
    """
    Padroniza todos os campos do alerta.
    
    Responsabilidades:
    - Remover inconsistências.
    - Preencher valores padrão.
    - Converter nomes para um formato único (ex: lowercase).
    """
    normalized = {}
    
    for key, value in alert.items():
        if isinstance(value, str):
            normalized[key] = value.strip().lower()
        else:
            normalized[key] = value
            
    # Garantir chaves padrão mesmo que ausentes
    normalized.setdefault("host", "unknown")
    normalized.setdefault("trigger", "unknown")
    normalized.setdefault("severity", "info")
    normalized.setdefault("timestamp", "unknown")
    
    return normalized
