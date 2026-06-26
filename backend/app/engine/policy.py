from typing import List
from app.models.analysis import AnalysisResult

def evaluate_channels(analysis: AnalysisResult) -> List[str]:
    """
    Policy Engine: Decide quais canais de destino devem ser acionados
    com base nas regras de negócio e risco do alerta.
    
    Regras:
    - Risco critical ou high: telegram, teams, pdf, dashboard, api
    - Risco medium: telegram, dashboard, api
    - Risco low: telegram, api
    """
    risk = analysis.decision.risk.lower()

    if analysis.event_lifecycle_status == "resolved":
        return ["telegram", "api"]
    if risk in ["critical", "high"]:
        return ["telegram", "teams", "pdf", "dashboard", "api"]
    elif risk == "medium":
        return ["telegram", "dashboard", "api"]
    else:
        return ["telegram", "api"]
