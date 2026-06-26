from app.models.analysis import AnalysisResult, DraftReport

def render(analysis: AnalysisResult) -> DraftReport:
    """
    Renderiza um rascunho simplificado para o Telegram.
    """
    decision = analysis.decision
    alert = analysis.normalized_alert

    if analysis.event_lifecycle_status == "resolved":
        raw_content = f"""
✅ **EVENTO RECUPERADO - {analysis.category.upper()}**

O incidente no host **{alert.get('host', 'unknown')}** foi marcado como resolvido.

**Resumo:**
- Host: {alert.get('host', 'unknown')}
- Alerta: {alert.get('trigger', 'unknown')}
- Severidade original: {alert.get('severity', 'unknown')}
- Horário: {alert.get('timestamp', 'unknown')}

**Estado:**
- Ciclo de vida: RESOLVED
- Risco atual: {decision.risk.upper()}
- Aprovação Humana: Não

**Recomendação:**
- {decision.recommended_action}
"""
        return DraftReport(
            title="Telegram Recovery Notification",
            summary=f"Recovery on {alert.get('host')} for {alert.get('trigger')}",
            risk=decision.risk,
            icon=decision.icon,
            sections=[
                {"name": "header", "content": "EVENTO RECUPERADO"},
                {"name": "details", "content": alert},
                {"name": "recovery", "content": decision.model_dump()},
            ],
            target_channel="telegram",
            raw_content=raw_content.strip(),
        )

    recommended_str = "\n".join([f"- {act}" for act in analysis.correlations])
    raw_content = f"""
{decision.icon} **ALERTA DE PRIORIDADE {decision.priority.upper()} - {analysis.category.upper()}**

Incidente registrado no host **{alert.get('host', 'unknown')}**.

**Resumo:**
- Host: {alert.get('host', 'unknown')}
- Alerta: {alert.get('trigger', 'unknown')}
- Severidade: {alert.get('severity', 'unknown')}
- Horário: {alert.get('timestamp', 'unknown')}

**Análise:**
- Risco: {decision.risk.upper()} {decision.icon}
- Aprovação Humana: {"Sim" if decision.human_approval_required else "Não"}

**Recomendações:**
{recommended_str}
"""
    return DraftReport(
        title="Telegram Incident Notification",
        summary=f"Incident on {alert.get('host')} classified as {analysis.category}",
        risk=decision.risk,
        icon=decision.icon,
        sections=[
            {"name": "header", "content": f"ALERTA PRIORIDADE {decision.priority.upper()}"},
            {"name": "details", "content": alert},
            {"name": "actions", "content": analysis.correlations}
        ],
        target_channel="telegram",
        raw_content=raw_content.strip()
    )
