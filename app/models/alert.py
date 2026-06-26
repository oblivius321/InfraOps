from pydantic import BaseModel, Field
from typing import Any, Dict, Optional

class AlertInput(BaseModel):
    """
    Representação bruta do alerta recebido pela API.
    """
    host: Optional[str] = None
    trigger: Optional[str] = None
    severity: Optional[str] = None
    timestamp: Optional[str] = None
    status: Optional[str] = None
    event_status: Optional[str] = None
    details: Dict[str, Any] = Field(default_factory=dict)
