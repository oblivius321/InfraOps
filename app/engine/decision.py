from typing import Any, Dict, List

def make_decision(
    context: Dict[str, Any],
    alert: Dict[str, Any],
    category: str,
    correlations: List[str],
    event_lifecycle_status: str = "unknown",
) -> Dict[str, Any]:
    """
    Recebe todo o contexto e calcula:
    - risk
    - priority
    - human_approval_required
    - recommended_action
    - confidence (low | medium | high)
    - icon (emoji correspondente ao risco)
    
    Tudo baseado em regras.
    """
    severity = alert.get("severity", "info")
    
    risk = "low"
    priority = "p4"
    human_approval_required = False
    confidence = "high"
    recommended_action = "Acompanhar alerta e investigar logs básicos."
    icon = "🟢"

    if event_lifecycle_status == "resolved":
        recommended_action = (
            "Evento de recuperação confirmado. Monitorar a estabilidade do serviço "
            "e registrar a recuperação."
        )
        icon = "✅"
    elif severity in ["high", "disaster", "critical"]:
        risk = "critical" if severity == "disaster" else "high"
        priority = "p1"
        human_approval_required = True
        recommended_action = f"Escalonar para equipe de {category.upper()} imediatamente. Executar: " + ", ".join(correlations)
        confidence = "high"
        icon = "🚨" if risk == "critical" else "⚠️"
    elif severity in ["average", "warning"]:
        risk = "medium"
        priority = "p2" if category in ["database", "availability", "network"] else "p3"
        human_approval_required = False
        recommended_action = f"Verificar métricas de {category} e logs de aplicação. Dicas: " + ", ".join(correlations[:2])
        confidence = "medium"
        icon = "🟡"
        
    return {
        "risk": risk,
        "priority": priority,
        "human_approval_required": human_approval_required,
        "recommended_action": recommended_action,
        "confidence": confidence,
        "icon": icon
    }
