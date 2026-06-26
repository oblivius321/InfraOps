from typing import Any, Dict
from app.engine.normalizer import normalize
from app.engine.validator import validate
from app.engine.classifier import classify
from app.engine.correlator import correlate
from app.engine.context_builder import build_context
from app.engine.decision import make_decision
from app.engine.policy import evaluate_channels
from app.engine.presentation.engine import generate_drafts
from app.engine.prompt_builder import build_prompt
from app.engine.lifecycle import detect_event_lifecycle_status

from app.models.analysis import AnalysisResult, DecisionResult
from app.clients import OllamaClient
from app.services import LLMService
from app.config import load_settings

settings = load_settings()
ollama_client = OllamaClient(
    base_url=settings.ollama_base_url,
    model=settings.ollama_model,
    timeout=settings.ollama_timeout,
)
llm_service = LLMService(ollama_client, enabled=settings.llm_enabled)

def process_alert(alert_data: Dict[str, Any]) -> Dict[str, Any]:

    """
    Orquestra o pipeline completo do InfraOps Engine de forma auditável e modular.
    
    Estágios de execução:
    1. Normalize
    2. Validate (pode lançar ValidationError)
    3. Classify
    4. Correlate
    5. Build Context
    6. Make Decision
    7. Generate Audit Metadata & Checksum -> Cria o AnalysisResult
    8. Policy Engine (Decide canais de destino baseados em regras/risco)
    9. Presentation Engine (Gera os DraftReports modulares correspondentes)
    10. Prompt Builder (Gera os prompts com as restrições estritas do canal para a LLM)
    """
    # 1. Normalize
    normalized_alert = normalize(alert_data)
    
    # 2. Validate
    validate(normalized_alert)
    
    # 3. Classify
    category = classify(normalized_alert)

    event_lifecycle_status = detect_event_lifecycle_status(normalized_alert)
    
    # 4. Correlate
    correlations = correlate(normalized_alert, category)
    
    # 5. Build Context
    context = build_context(normalized_alert, category, correlations)
    
    # 6. Make Decision
    decision_data = make_decision(
        context,
        normalized_alert,
        category,
        correlations,
        event_lifecycle_status=event_lifecycle_status,
    )
    decision_result = DecisionResult(**decision_data)
    
    # 7. AnalysisResult (Contrato oficial do Engine com Checksum)
    analysis = AnalysisResult(
        original_alert=alert_data,
        normalized_alert=normalized_alert,
        event_lifecycle_status=event_lifecycle_status,
        category=category,
        correlations=correlations,
        context=context,
        decision=decision_result
    )
    analysis.content_checksum = analysis.calculate_content_checksum()
    analysis.execution_checksum = analysis.calculate_execution_checksum()
    
    # 8. Policy Engine
    active_channels = evaluate_channels(analysis)
    
    # 9. Presentation Engine (DraftReports)
    draft_reports = generate_drafts(analysis, active_channels)
    
    # 10. Prompt Builder (Prompts finais para a LLM)
    llm_prompts = {}
    for channel, draft in draft_reports.items():
        llm_prompts[channel] = build_prompt(draft)
        
    # 11. LLM Service (Polimento ou fallback automático)
    finished_reports = llm_service.generate_reports(
        llm_prompts,
        draft_reports,
        analysis_result=analysis,
    )
    
    return {
        "analysis_result": analysis.model_dump(),
        "active_channels": active_channels,
        "draft_reports": {c: d.model_dump() for c, d in draft_reports.items()},
        "llm_prompts": llm_prompts,
        "finished_reports": {c: r.model_dump() for c, r in finished_reports.items()}
    }
