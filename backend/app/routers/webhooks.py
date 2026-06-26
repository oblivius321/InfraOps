from fastapi import APIRouter, HTTPException, Header
from typing import Optional
import os
import logging
from app.models.alert import AlertInput
from app.models.analysis import PipelineResponse
from app.engine.pipeline import process_alert
from app.engine.exceptions import ValidationError as EngineValidationError
from app.integrations.zabbix import map_zabbix_payload
from app.store import store

logger = logging.getLogger("infraops.api")
INTERNAL_ERROR_MESSAGE = "Internal server error while processing alert."

router = APIRouter(tags=["webhooks"])

@router.post("/process", response_model=PipelineResponse)
async def process(alert: AlertInput):
    """
    Endpoint principal para processar alertas.
    Recebe os dados brutos, executa as políticas, renderiza apresentações, 
    prepara os prompts da LLM e retorna o payload estruturado.
    """
    try:
        alert_dict = alert.model_dump(exclude_unset=True)
        result = process_alert(alert_dict)
        store.add_alert(alert_dict, result)
        return result
        
    except EngineValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        logger.exception("Erro interno ao processar alerta no endpoint /process.")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR_MESSAGE)

@router.post("/webhooks/zabbix", response_model=PipelineResponse)
async def zabbix_webhook(
    payload: dict,
    x_infraops_token: Optional[str] = Header(None, alias="X-InfraOps-Token")
):
    """
    Webhook endpoint for Zabbix alerts.
    Translates raw Zabbix payloads and executes the engine pipeline.
    """
    expected_token = os.getenv("ZABBIX_WEBHOOK_TOKEN")
    if expected_token:
        if x_infraops_token != expected_token:
            raise HTTPException(status_code=401, detail="Token de autorização inválido ou ausente.")
            
    try:
        mapped_payload = map_zabbix_payload(payload)
        result = process_alert(mapped_payload)
        store.add_alert(mapped_payload, result)
        return result
    except EngineValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        logger.exception("Erro interno ao processar alerta no webhook do Zabbix.")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR_MESSAGE)
