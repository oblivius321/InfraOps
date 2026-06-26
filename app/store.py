"""
InfraOps In-Memory Store
Armazena alertas processados, incidentes e configurações em memória.
Funciona como um mini banco de dados temporário para demonstração.
"""
import threading
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from collections import defaultdict


class InMemoryStore:
    """Thread-safe in-memory store para dados do InfraOps."""

    def __init__(self):
        self._lock = threading.Lock()
        self._alerts: List[Dict[str, Any]] = []
        self._incidents: Dict[str, Dict[str, Any]] = {}
        self._pipeline_logs: List[Dict[str, Any]] = []
        self._settings: Dict[str, Any] = {
            # Engine & Alert Rules
            "auto_acknowledge_resolved": True,
            "correlation_time_window_seconds": 300,
            "deduplication_time_window_seconds": 60,
            "zabbix_webhook_token": "infraops-secret-zabbix-token-2026",
            "risk_critical_threshold": 80,
            "risk_high_threshold": 60,
            "risk_medium_threshold": 40,

            # LLM / Ollama
            "llm_enabled": True,
            "ollama_base_url": "http://localhost:11434",
            "ollama_model": "infraops-ai",
            "ollama_timeout": 60,
            "ollama_system_prompt": "Você é o assistente virtual da InfraOps. Analise o alerta de infraestrutura e crie um resumo executivo técnico com causa raiz provável e plano de ação.",

            # Notification Channels
            "active_channels": ["telegram", "teams", "pdf", "dashboard", "api"],
            "telegram_bot_token": "7123456789:AAF_example_token_abcdefg",
            "telegram_chat_id": "-100123456789",
            "teams_webhook_url": "https://outlook.office.com/webhook/example_webhook_url",
            
            # System Info
            "admin_email": "admin@infraops.local",
            "environment": "Desenvolvimento",
        }

    # ── Alerts ──────────────────────────────────────────────

    def add_alert(self, alert_data: Dict[str, Any], pipeline_result: Dict[str, Any]) -> Dict[str, Any]:
        """Salva um alerta processado e agrupa em incidentes."""
        with self._lock:
            record = {
                "id": len(self._alerts) + 1,
                "received_at": datetime.now(timezone.utc).isoformat(),
                "original_payload": alert_data,
                "analysis": pipeline_result.get("analysis_result", {}),
                "active_channels": pipeline_result.get("active_channels", []),
                "finished_reports": pipeline_result.get("finished_reports", {}),
                "status": "open",
            }

            # Extrair campos do analysis para acesso rápido
            analysis = record["analysis"]
            normalized = analysis.get("normalized_alert", {})
            decision = analysis.get("decision", {})

            record["host"] = normalized.get("host", "unknown")
            record["trigger"] = normalized.get("trigger", "unknown")
            record["severity"] = normalized.get("severity", "info")
            record["risk"] = decision.get("risk", "low")
            record["priority"] = decision.get("priority", "p4")
            record["category"] = analysis.get("category", "unknown")
            record["lifecycle"] = analysis.get("event_lifecycle_status", "unknown")

            if record["lifecycle"] == "resolved":
                record["status"] = "resolved"

            self._alerts.append(record)

            # Agrupar em incidente
            self._group_into_incident(record)

            # Salvar log do pipeline
            self._add_pipeline_log(record)

            return record

    def get_alerts(self, severity: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retorna alertas com filtros opcionais."""
        with self._lock:
            results = list(reversed(self._alerts))

            if severity and severity != "all":
                results = [a for a in results if a.get("risk", "").lower() == severity.lower()]

            if search:
                search_lower = search.lower()
                results = [a for a in results if (
                    search_lower in a.get("host", "").lower() or
                    search_lower in a.get("trigger", "").lower() or
                    search_lower in a.get("category", "").lower()
                )]

            return results

    def get_alert_by_id(self, alert_id: int) -> Optional[Dict[str, Any]]:
        """Retorna um alerta específico pelo ID."""
        with self._lock:
            for alert in self._alerts:
                if alert["id"] == alert_id:
                    return alert
            return None

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas agregadas dos alertas."""
        with self._lock:
            total = len(self._alerts)
            critical = sum(1 for a in self._alerts if a.get("risk") == "critical")
            high = sum(1 for a in self._alerts if a.get("risk") == "high")
            medium = sum(1 for a in self._alerts if a.get("risk") == "medium")
            low = sum(1 for a in self._alerts if a.get("risk") == "low")
            resolved = sum(1 for a in self._alerts if a.get("status") == "resolved")
            open_count = total - resolved

            # Calcular alertas por hora (últimas 24 entradas)
            alerts_by_hour: Dict[str, int] = defaultdict(int)
            categories_count: Dict[str, int] = defaultdict(int)
            hosts_count: Dict[str, int] = defaultdict(int)

            for a in self._alerts:
                hour = a.get("received_at", "")[:13]  # "2026-06-26T08"
                if hour:
                    alerts_by_hour[hour] += 1
                cat = a.get("category", "unknown")
                categories_count[cat] += 1
                host = a.get("host", "unknown")
                hosts_count[host] += 1

            return {
                "total": total,
                "critical": critical,
                "high": high,
                "medium": medium,
                "low": low,
                "resolved": resolved,
                "open": open_count,
                "alerts_by_hour": dict(alerts_by_hour),
                "categories": dict(categories_count),
                "top_hosts": dict(sorted(hosts_count.items(), key=lambda x: x[1], reverse=True)[:10]),
            }

    # ── Incidents ───────────────────────────────────────────

    def _group_into_incident(self, alert_record: Dict[str, Any]):
        """Agrupa alertas do mesmo host+trigger em um incidente."""
        key = f"{alert_record['host']}::{alert_record['trigger']}"

        if key in self._incidents:
            incident = self._incidents[key]
            incident["alert_ids"].append(alert_record["id"])
            incident["alert_count"] = len(incident["alert_ids"])
            incident["last_occurrence"] = alert_record["received_at"]
            incident["severity"] = alert_record["risk"]

            if alert_record["lifecycle"] == "resolved":
                incident["status"] = "resolved"
                incident["resolved_at"] = alert_record["received_at"]
        else:
            self._incidents[key] = {
                "id": len(self._incidents) + 1,
                "key": key,
                "host": alert_record["host"],
                "trigger": alert_record["trigger"],
                "category": alert_record["category"],
                "severity": alert_record["risk"],
                "status": "open",
                "acknowledged": False,
                "acknowledged_by": None,
                "alert_ids": [alert_record["id"]],
                "alert_count": 1,
                "first_occurrence": alert_record["received_at"],
                "last_occurrence": alert_record["received_at"],
                "resolved_at": None,
            }

    def get_incidents(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retorna incidentes com filtro opcional."""
        with self._lock:
            results = list(self._incidents.values())
            results.sort(key=lambda x: x["last_occurrence"], reverse=True)

            if status and status != "all":
                results = [i for i in results if i["status"] == status]

            return results

    def acknowledge_incident(self, incident_id: int, user: str = "admin") -> Optional[Dict[str, Any]]:
        """Marca um incidente como reconhecido."""
        with self._lock:
            for incident in self._incidents.values():
                if incident["id"] == incident_id:
                    incident["acknowledged"] = True
                    incident["acknowledged_by"] = user
                    incident["status"] = "acknowledged"
                    return incident
            return None

    # ── Pipeline Logs ───────────────────────────────────────

    def _add_pipeline_log(self, alert_record: Dict[str, Any]):
        """Adiciona um log de execução do pipeline."""
        analysis = alert_record.get("analysis", {})
        log = {
            "id": len(self._pipeline_logs) + 1,
            "timestamp": alert_record["received_at"],
            "alert_id": alert_record["id"],
            "host": alert_record["host"],
            "trigger": alert_record["trigger"],
            "stages": [
                {"name": "Normalize", "status": "success", "detail": f"Host: {alert_record['host']}"},
                {"name": "Validate", "status": "success", "detail": "Campos obrigatórios validados"},
                {"name": "Classify", "status": "success", "detail": f"Categoria: {alert_record['category']}"},
                {"name": "Correlate", "status": "success", "detail": f"{len(analysis.get('correlations', []))} correlações"},
                {"name": "Decide", "status": "success", "detail": f"Risco: {alert_record['risk']}"},
                {"name": "Render", "status": "success", "detail": f"Canais: {', '.join(alert_record['active_channels'])}"},
            ],
            "total_channels": len(alert_record["active_channels"]),
            "risk": alert_record["risk"],
            "used_llm": any(
                r.get("used_llm", False)
                for r in alert_record.get("finished_reports", {}).values()
                if isinstance(r, dict)
            ),
        }
        self._pipeline_logs.append(log)

    def get_pipeline_logs(self) -> List[Dict[str, Any]]:
        """Retorna logs de execução do pipeline."""
        with self._lock:
            return list(reversed(self._pipeline_logs))

    # ── Policies ────────────────────────────────────────────

    def get_policies(self) -> List[Dict[str, Any]]:
        """Retorna as regras de roteamento atuais."""
        return [
            {
                "id": 1,
                "name": "Critical & High Risk",
                "condition": "risk in ['critical', 'high']",
                "description": "Alertas de risco crítico ou alto são enviados para todos os canais disponíveis.",
                "channels": ["telegram", "teams", "pdf", "dashboard", "api"],
                "enabled": True,
            },
            {
                "id": 2,
                "name": "Medium Risk",
                "condition": "risk == 'medium'",
                "description": "Alertas de risco médio são enviados para Telegram, Dashboard e API.",
                "channels": ["telegram", "dashboard", "api"],
                "enabled": True,
            },
            {
                "id": 3,
                "name": "Low Risk",
                "condition": "risk == 'low'",
                "description": "Alertas de baixo risco são enviados apenas para Telegram e API.",
                "channels": ["telegram", "api"],
                "enabled": True,
            },
            {
                "id": 4,
                "name": "Resolved Events",
                "condition": "lifecycle == 'resolved'",
                "description": "Eventos de recuperação são notificados via Telegram e API.",
                "channels": ["telegram", "api"],
                "enabled": True,
            },
        ]

    # ── Integrations ────────────────────────────────────────

    def get_integrations(self) -> List[Dict[str, Any]]:
        """Retorna status das integrações."""
        with self._lock:
            last_alert_time = self._alerts[-1]["received_at"] if self._alerts else None
            alert_count = len(self._alerts)

            llm_calls = sum(
                1 for log in self._pipeline_logs if log.get("used_llm")
            )

        return [
            {
                "id": "zabbix",
                "name": "Zabbix",
                "icon": "📡",
                "status": "active" if alert_count > 0 else "waiting",
                "description": "Recebe alertas via webhook HTTP POST.",
                "endpoint": "/webhooks/zabbix",
                "last_activity": last_alert_time,
                "metrics": {"alerts_received": alert_count},
            },
            {
                "id": "ollama",
                "name": "Ollama LLM",
                "icon": "🧠",
                "status": "active" if self._settings.get("llm_enabled") else "disabled",
                "description": "Motor de IA local para polimento de relatórios.",
                "endpoint": self._settings.get("ollama_base_url", "http://localhost:11434"),
                "last_activity": None,
                "metrics": {"llm_calls": llm_calls, "model": self._settings.get("ollama_model", "unknown")},
            },
            {
                "id": "telegram",
                "name": "Telegram",
                "icon": "💬",
                "status": "configured" if "telegram" in self._settings.get("active_channels", []) else "disabled",
                "description": "Envia notificações para grupo/canal do Telegram.",
                "endpoint": "Bot API",
                "last_activity": None,
                "metrics": {},
            },
            {
                "id": "teams",
                "name": "Microsoft Teams",
                "icon": "👥",
                "status": "configured" if "teams" in self._settings.get("active_channels", []) else "disabled",
                "description": "Envia Adaptive Cards para canal do Teams.",
                "endpoint": "Webhook URL",
                "last_activity": None,
                "metrics": {},
            },
        ]

    # ── Settings ────────────────────────────────────────────

    def get_settings(self) -> Dict[str, Any]:
        """Retorna configurações atuais."""
        with self._lock:
            return dict(self._settings)

    def update_settings(self, new_settings: Dict[str, Any]) -> Dict[str, Any]:
        """Atualiza configurações."""
        with self._lock:
            for key, value in new_settings.items():
                if key in self._settings:
                    self._settings[key] = value
            return dict(self._settings)

    def clear_data(self):
        """Limpa todo o histórico de alertas e incidentes."""
        with self._lock:
            self._alerts.clear()
            self._incidents.clear()
            self._pipeline_logs.clear()

    def reset_settings(self) -> Dict[str, Any]:
        """Restaura configurações para o padrão."""
        with self._lock:
            self._settings = {
                # Engine & Alert Rules
                "auto_acknowledge_resolved": True,
                "correlation_time_window_seconds": 300,
                "deduplication_time_window_seconds": 60,
                "zabbix_webhook_token": "infraops-secret-zabbix-token-2026",
                "risk_critical_threshold": 80,
                "risk_high_threshold": 60,
                "risk_medium_threshold": 40,

                # LLM / Ollama
                "llm_enabled": True,
                "ollama_base_url": "http://localhost:11434",
                "ollama_model": "infraops-ai",
                "ollama_timeout": 60,
                "ollama_system_prompt": "Você é o assistente virtual da InfraOps. Analise o alerta de infraestrutura e crie um resumo executivo técnico com causa raiz provável e plano de ação.",

                # Notification Channels
                "active_channels": ["telegram", "teams", "pdf", "dashboard", "api"],
                "telegram_bot_token": "7123456789:AAF_example_token_abcdefg",
                "telegram_chat_id": "-100123456789",
                "teams_webhook_url": "https://outlook.office.com/webhook/example_webhook_url",
                
                # System Info
                "admin_email": "admin@infraops.local",
                "environment": "Desenvolvimento",
            }
            return dict(self._settings)


# Instância global singleton
store = InMemoryStore()
