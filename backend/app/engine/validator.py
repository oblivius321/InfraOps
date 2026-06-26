from typing import Any, Dict
from app.engine.exceptions import ValidationError

def validate(alert: Dict[str, Any]) -> None:
    """
    Valida se os dados essenciais estão presentes e corretos no alerta.
    
    Responsabilidades:
    - Validar se host, trigger, severity e timestamp existem.
    - Impedir a continuidade caso dados essenciais estejam ausentes ou com valor 'unknown'.
    - Levantar erros de validação (ValidationError).
    """
    required_fields = ["host", "trigger", "severity", "timestamp"]
    
    missing_fields = []
    invalid_fields = []
    
    for field in required_fields:
        if field not in alert:
            missing_fields.append(field)
        elif not alert[field] or alert[field] == "unknown":
            invalid_fields.append(field)
            
    errors = []
    if missing_fields:
        errors.append(f"Campos ausentes: {', '.join(missing_fields)}")
    if invalid_fields:
        errors.append(f"Campos inválidos ou não informados ('unknown'): {', '.join(invalid_fields)}")
        
    if errors:
        raise ValidationError(" | ".join(errors))
