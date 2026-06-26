from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from app.store import store

router = APIRouter(prefix="/api/alerts", tags=["alerts"])

@router.get("")
async def list_alerts(
    severity: Optional[str] = Query(None, description="Filter by risk level"),
    search: Optional[str] = Query(None, description="Search by host or trigger"),
):
    """Lista todos os alertas processados com filtros opcionais."""
    return store.get_alerts(severity=severity, search=search)

@router.get("/stats")
async def alert_stats():
    """Retorna estatísticas agregadas dos alertas."""
    return store.get_stats()

@router.get("/{alert_id}")
async def get_alert(alert_id: int):
    """Retorna detalhes de um alerta específico."""
    alert = store.get_alert_by_id(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alerta não encontrado.")
    return alert
