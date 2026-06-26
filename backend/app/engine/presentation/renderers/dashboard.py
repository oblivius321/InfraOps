from app.models.analysis import AnalysisResult, DraftReport

def render(analysis: AnalysisResult) -> DraftReport:
    """
    Renderiza uma apresentação concisa para painéis (Dashboard) sem emojis e sem explicações.
    """
    decision = analysis.decision
    alert = analysis.normalized_alert
    
    raw_content = f"""
INCIDENT REPORT
Host: {alert.get('host', 'unknown')}
Trigger: {alert.get('trigger', 'unknown')}
Category: {analysis.category}
Risk: {decision.risk.upper()}
Priority: {decision.priority.upper()}
Approval Required: {decision.human_approval_required}
Confidence: {decision.confidence}
Actions: {", ".join(analysis.correlations)}
"""
    return DraftReport(
        title="Dashboard Feed Item",
        summary=f"Incident {alert.get('trigger')} on {alert.get('host')}",
        risk=decision.risk,
        icon=decision.icon,
        sections=[
            {"name": "metadata", "content": {
                "host": alert.get("host"),
                "trigger": alert.get("trigger"),
                "risk": decision.risk,
                "priority": decision.priority,
                "approval": decision.human_approval_required,
                "actions": analysis.correlations
            }}
        ],
        target_channel="dashboard",
        raw_content=raw_content.strip()
    )
