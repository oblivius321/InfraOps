class EngineException(Exception):
    """Exceção base para o InfraOps Engine."""
    pass

class ValidationError(EngineException):
    """Levantada quando um alerta não passa na validação de negócios (validator.py)."""
    pass
