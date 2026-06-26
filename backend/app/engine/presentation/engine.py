from typing import Dict, List
from app.models.analysis import AnalysisResult, DraftReport
from app.engine.presentation.renderers import telegram, teams, dashboard, pdf, api

RENDERERS = {
    "telegram": telegram.render,
    "teams": teams.render,
    "dashboard": dashboard.render,
    "pdf": pdf.render,
    "api": api.render,
}

def generate_drafts(analysis: AnalysisResult, channels: List[str]) -> Dict[str, DraftReport]:
    """
    Presentation Engine: Roda os renderizadores específicos para os canais selecionados.
    """
    drafts = {}
    for channel in channels:
        if channel in RENDERERS:
            drafts[channel] = RENDERERS[channel](analysis)
    return drafts
