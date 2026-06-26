from app.models.analysis import AnalysisResult, DraftReport

def render(analysis: AnalysisResult) -> DraftReport:
    """
    Renderiza um relatório formal e completo para PDF.
    """
    decision = analysis.decision
    alert = analysis.normalized_alert
    context = analysis.context
    
    actions_list = "\n".join([f"{i+1}. {act.capitalize()}" for i, act in enumerate(analysis.correlations)])
    
    raw_content = f"""
# INFRAOPS TECHNICAL ANALYSIS REPORT

## 1. Executive Summary
This document provides an official analysis report for the incident detected on host '{alert.get('host', 'unknown')}' involving the trigger '{alert.get('trigger', 'unknown')}' at '{alert.get('timestamp', 'unknown')}'. The InfraOps Engine has categorized this incident under '{analysis.category.upper()}'.

## 2. Risk and Decision Assessment
- Calculated Risk: {decision.risk.upper()}
- Incident Priority: {decision.priority.upper()}
- Analysis Confidence: {decision.confidence.upper()}
- Human Remediation Approval: {"REQUIRED" if decision.human_approval_required else "NOT REQUIRED"}

## 3. Evidence and Context
- Original Severity: {alert.get('severity', 'unknown')}
- Incident History: {context.get('history', [])}
- Network Topology Context: {context.get('topology', {})}
- Associated Metric Outliers: {context.get('metrics', {})}

## 4. Recommended Actions
The SRE or NOC operators are recommended to perform the following diagnostics/remediations:
{actions_list}

---
Report ID: {analysis.report_id}
Generated At: {analysis.generated_at}
Engine Version: {analysis.engine_version}
Content Checksum: {analysis.content_checksum}
Execution Checksum: {analysis.execution_checksum}
"""
    return DraftReport(
        title="PDF Executive Report",
        summary=f"Full analysis of {alert.get('trigger')} on {alert.get('host')}",
        risk=decision.risk,
        icon=decision.icon,
        sections=[
            {"name": "executive_summary", "content": alert},
            {"name": "risk_assessment", "content": decision.model_dump()},
            {"name": "context", "content": context},
            {"name": "remediation_plan", "content": analysis.correlations}
        ],
        target_channel="pdf",
        raw_content=raw_content.strip()
    )
