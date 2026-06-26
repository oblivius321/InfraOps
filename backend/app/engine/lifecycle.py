from typing import Any, Dict


RESOLVED_STATUSES = {
    "resolved",
    "ok",
    "recovery",
    "recovered",
    "closed",
}

PROBLEM_STATUSES = {
    "problem",
    "alert",
    "firing",
    "open",
}


def detect_event_lifecycle_status(alert: Dict[str, Any]) -> str:
    """
    Detecta o ciclo de vida sem alterar a categoria técnica do incidente.
    """
    candidates = []

    for container_name in (None, "metadata", "details"):
        container = alert if container_name is None else alert.get(container_name, {})
        if not isinstance(container, dict):
            continue
        for key in ("event_lifecycle_status", "event_status", "status"):
            value = container.get(key)
            if value is not None:
                candidates.append(str(value).strip().lower())

    for status in candidates:
        if status in RESOLVED_STATUSES:
            return "resolved"
        if status in PROBLEM_STATUSES:
            return "problem"

    return "unknown"
