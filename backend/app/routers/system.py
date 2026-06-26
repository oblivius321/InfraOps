from fastapi import APIRouter
from app.store import store

router = APIRouter(prefix="/api", tags=["system"])

@router.get("/policies")
async def list_policies():
    """Retorna regras de política atuais."""
    return store.get_policies()

@router.get("/pipeline/logs")
async def pipeline_logs():
    """Retorna logs de execução do pipeline."""
    return store.get_pipeline_logs()

@router.get("/integrations")
async def list_integrations():
    """Retorna status das integrações."""
    return store.get_integrations()

@router.get("/analytics")
async def analytics():
    """Retorna dados para gráficos e métricas."""
    return store.get_stats()

@router.get("/settings")
async def get_settings():
    """Retorna configurações atuais."""
    return store.get_settings()

@router.put("/settings")
async def update_settings(settings: dict):
    """Atualiza configurações."""
    return store.update_settings(settings)

@router.post("/system/clear")
async def clear_system_data():
    """Limpa todos os dados de incidentes e alertas em memória."""
    store.clear_data()
    return {"status": "success", "message": "Todos os dados históricos foram removidos."}

@router.post("/system/reset-settings")
async def reset_system_settings():
    """Restaura as configurações para o padrão de fábrica."""
    settings = store.reset_settings()
    return {"status": "success", "settings": settings}
