from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from app.store import store

router = APIRouter(prefix="/api/incidents", tags=["incidents"])

@router.get("")
async def list_incidents(
    status: Optional[str] = Query(None, description="Filter by status: open, acknowledged, resolved"),
):
    """Lista incidentes agrupados."""
    return store.get_incidents(status=status)

@router.post("/{incident_id}/acknowledge")
async def acknowledge_incident(incident_id: int):
    """Marca um incidente como reconhecido."""
    result = store.acknowledge_incident(incident_id)
    if not result:
        raise HTTPException(status_code=404, detail="Incidente não encontrado.")
    return result
