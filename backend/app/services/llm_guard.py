import re

from app.models.analysis import AnalysisResult, FinishedReport


_RISK_PATTERN = re.compile(
    r"""["']?\b(?:risk|risco)["']?\s*(?::|=|-|\bis\b)\s*["']?(critical|high|medium|low|resolved)\b""",
    re.IGNORECASE,
)
_PRIORITY_PATTERN = re.compile(
    r"""["']?\b(?:priority|prioridade)["']?\s*(?::|=|-|\bis\b)\s*["']?(p[1-4]|recovery)\b""",
    re.IGNORECASE,
)
_SEVERITY_PATTERN = re.compile(
    r"""["']?\b(?:severity|severidade)["']?\s*(?::|=|-|\bis\b)\s*["']?(disaster|critical|high|average|warning|info|not classified)\b""",
    re.IGNORECASE,
)
_UNSUPPORTED_ACTION_CLAIMS = re.compile(
    r"\b(resolvido|corrigido|reiniciado|executado|resolved|fixed|restarted|executed)\b",
    re.IGNORECASE,
)


def _contains_contradiction(pattern: re.Pattern[str], content: str, expected: str) -> bool:
    values = {match.lower() for match in pattern.findall(content)}
    return bool(values) and values != {expected.lower()}


def validate_finished_report(
    analysis_result: AnalysisResult,
    finished_report: FinishedReport,
) -> bool:
    """
    Valida contradições simples antes de aceitar texto produzido pela LLM.
    """
    content = finished_report.content.strip()
    if not content:
        return False

    decision = analysis_result.decision
    if _contains_contradiction(_RISK_PATTERN, content, decision.risk):
        return False
    if _contains_contradiction(_PRIORITY_PATTERN, content, decision.priority):
        return False

    severity = str(analysis_result.normalized_alert.get("severity", "")).strip()
    if severity and _contains_contradiction(_SEVERITY_PATTERN, content, severity):
        return False

    if (
        analysis_result.event_lifecycle_status == "problem"
        and _UNSUPPORTED_ACTION_CLAIMS.search(content)
    ):
        return False

    return True
