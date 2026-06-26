from app.models.analysis import AnalysisResult, DraftReport

def render(analysis: AnalysisResult) -> DraftReport:
    """
    Renderiza um rascunho adequado para Teams Adaptive Cards.
    """
    decision = analysis.decision
    alert = analysis.normalized_alert
    
    recommended_str = "\n".join([f"* {act}" for act in analysis.correlations])
    raw_content = f"""
### {decision.icon} Incident Alert: {decision.priority.upper()} - {analysis.category.upper()}

**Host:** {alert.get('host', 'unknown')}
**Trigger:** {alert.get('trigger', 'unknown')}
**Timestamp:** {alert.get('timestamp', 'unknown')}

**Risk Assessment:**
- Calculated Risk: {decision.risk.upper()} ({decision.icon})
- Confidence: {decision.confidence.upper()}
- Human Approval: {"Required" if decision.human_approval_required else "Not Required"}

**Recommended Human Actions:**
{recommended_str}
"""
    return DraftReport(
        title="MS Teams Notification Draft",
        summary=f"Alert {decision.priority} on {alert.get('host')}",
        risk=decision.risk,
        icon=decision.icon,
        sections=[
            {"name": "summary", "content": alert},
            {"name": "risk_assessment", "content": decision.model_dump()},
            {"name": "actions", "content": analysis.correlations}
        ],
        target_channel="teams",
        raw_content=raw_content.strip()
    )
