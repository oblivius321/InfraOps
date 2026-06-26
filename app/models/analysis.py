from pydantic import BaseModel, Field
from typing import Any, Dict, List, Literal, Optional
from datetime import datetime
import uuid
import hashlib
import json

class DecisionResult(BaseModel):
    """
    Representa a decisão calculada pelo motor Python.
    """
    risk: str
    priority: str
    human_approval_required: bool
    recommended_action: str
    confidence: str
    icon: str

class AnalysisResult(BaseModel):
    """
    Contrato oficial e auditável gerado pelo InfraOps Engine.
    """
    version: str = "1.0"
    generated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    engine_version: str = "1.0.0"
    report_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    execution_checksum: str = ""
    content_checksum: str = ""
    original_alert: Dict[str, Any]
    normalized_alert: Dict[str, Any]
    event_lifecycle_status: Literal["problem", "resolved", "unknown"] = "unknown"
    category: str
    correlations: List[str]
    context: Dict[str, Any]
    decision: DecisionResult

    def calculate_content_checksum(self) -> str:
        """
        Calcula o checksum do conteúdo técnico (sem IDs únicos) para verificar igualdade técnica.
        """
        payload = {
            "normalized_alert": self.normalized_alert,
            "category": self.category,
            "correlations": self.correlations,
            "context": self.context,
            "decision": self.decision.model_dump()
        }
        serialized = json.dumps(payload, sort_keys=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def calculate_execution_checksum(self) -> str:
        """
        Calcula o checksum da execução específica (incluindo o report_id gerado unicamente e o checksum de conteúdo).
        """
        payload = {
            "report_id": self.report_id,
            "content_checksum": self.content_checksum
        }
        serialized = json.dumps(payload, sort_keys=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

class DraftReport(BaseModel):
    """
    Objeto que representa a apresentação bruta de um canal de destino antes do polimento da LLM.
    """
    title: str
    summary: str
    risk: str
    icon: str
    sections: List[Dict[str, Any]]
    target_channel: str
    raw_content: str

class FinishedReport(BaseModel):
    """
    Representa o relatório final polido pela LLM ou retornado via fallback.
    """
    channel: str
    content: str
    used_llm: bool
    fallback_used: bool
    fallback_reason: Optional[str] = None
    model: Optional[str] = None
    generation_time_ms: Optional[int] = None

class PipelineResponse(BaseModel):
    """
    Resposta estruturada final retornada pelo pipeline do FastAPI.
    """
    analysis_result: AnalysisResult
    active_channels: List[str]
    draft_reports: Dict[str, DraftReport]
    llm_prompts: Dict[str, str]
    finished_reports: Dict[str, FinishedReport]

