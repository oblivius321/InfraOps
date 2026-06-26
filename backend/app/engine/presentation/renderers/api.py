import json
from app.models.analysis import AnalysisResult, DraftReport

def render(analysis: AnalysisResult) -> DraftReport:
    """
    Retorna o rascunho em JSON limpo e formatado.
    """
    raw_json = analysis.model_dump()
    return DraftReport(
        title="API JSON Output",
        summary="Raw Analysis Result Payload",
        risk=analysis.decision.risk,
        icon=analysis.decision.icon,
        sections=[{"name": "payload", "content": raw_json}],
        target_channel="api",
        raw_content=json.dumps(raw_json, indent=2, ensure_ascii=False)
    )
