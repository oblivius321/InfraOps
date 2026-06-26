from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.routers import alerts, incidents, system, webhooks

logger = logging.getLogger("infraops.api")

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

# Registrando as rotas
app.include_router(webhooks.router)
app.include_router(alerts.router)
app.include_router(incidents.router)
app.include_router(system.router)

@app.get("/health")
async def health_check():
    return {"status": "ok", "engine": "running"}
