from fastapi import FastAPI, HTTPException, Header, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from typing import Optional
import logging
import os

from app.models.alert import AlertInput
from app.models.analysis import PipelineResponse
from app.engine.pipeline import process_alert
from app.engine.exceptions import ValidationError as EngineValidationError
from app.integrations.zabbix import map_zabbix_payload
from app.store import store

logger = logging.getLogger("infraops.api")
INTERNAL_ERROR_MESSAGE = "Internal server error while processing alert."

app = FastAPI(
    title="InfraOps",
    description="Motor de Análise e Apresentação de Incidentes de Infraestrutura",
    version="1.0.0"
)

# CORS para o React dev server (porta 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Endpoints Existentes ────────────────────────────────────


@app.post("/process", response_model=PipelineResponse)
async def process(alert: AlertInput):
    """
    Endpoint principal para processar alertas.
    Recebe os dados brutos, executa as políticas, renderiza apresentações, 
    prepara os prompts da LLM e retorna o payload estruturado.
    """
    try:
        alert_dict = alert.model_dump(exclude_unset=True)
        
        # Processamento pelo pipeline modularizado
        result = process_alert(alert_dict)
        
        # Salvar no store em memória
        store.add_alert(alert_dict, result)
        
        return result
        
    except EngineValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        logger.exception("Erro interno ao processar alerta no endpoint /process.")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR_MESSAGE)

@app.post("/webhooks/zabbix", response_model=PipelineResponse)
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
        
        # Salvar no store em memória
        store.add_alert(mapped_payload, result)
        
        return result
    except EngineValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        logger.exception("Erro interno ao processar alerta no webhook do Zabbix.")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR_MESSAGE)


# ── Novos Endpoints da API ──────────────────────────────────


@app.get("/api/alerts")
async def list_alerts(
    severity: Optional[str] = Query(None, description="Filter by risk level"),
    search: Optional[str] = Query(None, description="Search by host or trigger"),
):
    """Lista todos os alertas processados com filtros opcionais."""
    return store.get_alerts(severity=severity, search=search)


@app.get("/api/alerts/stats")
async def alert_stats():
    """Retorna estatísticas agregadas dos alertas."""
    return store.get_stats()


@app.get("/api/alerts/{alert_id}")
async def get_alert(alert_id: int):
    """Retorna detalhes de um alerta específico."""
    alert = store.get_alert_by_id(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alerta não encontrado.")
    return alert


@app.get("/api/incidents")
async def list_incidents(
    status: Optional[str] = Query(None, description="Filter by status: open, acknowledged, resolved"),
):
    """Lista incidentes agrupados."""
    return store.get_incidents(status=status)


@app.post("/api/incidents/{incident_id}/acknowledge")
async def acknowledge_incident(incident_id: int):
    """Marca um incidente como reconhecido."""
    result = store.acknowledge_incident(incident_id)
    if not result:
        raise HTTPException(status_code=404, detail="Incidente não encontrado.")
    return result


@app.get("/api/policies")
async def list_policies():
    """Retorna regras de política atuais."""
    return store.get_policies()


@app.get("/api/pipeline/logs")
async def pipeline_logs():
    """Retorna logs de execução do pipeline."""
    return store.get_pipeline_logs()


@app.get("/api/integrations")
async def list_integrations():
    """Retorna status das integrações."""
    return store.get_integrations()


@app.get("/api/analytics")
async def analytics():
    """Retorna dados para gráficos e métricas."""
    return store.get_stats()


@app.get("/api/settings")
async def get_settings():
    """Retorna configurações atuais."""
    return store.get_settings()


@app.put("/api/settings")
async def update_settings(settings: dict):
    """Atualiza configurações."""
    return store.update_settings(settings)


@app.post("/api/system/clear")
async def clear_system_data():
    """Limpa todos os dados de incidentes e alertas em memória."""
    store.clear_data()
    return {"status": "success", "message": "Todos os dados históricos foram removidos."}


@app.post("/api/system/reset-settings")
async def reset_system_settings():
    """Restaura as configurações para o padrão de fábrica."""
    settings = store.reset_settings()
    return {"status": "success", "settings": settings}


@app.get("/health")
async def health_check():
    return {"status": "ok", "engine": "running"}
