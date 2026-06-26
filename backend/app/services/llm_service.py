import logging
import time
from typing import Dict, Any, Optional
from app.clients import OllamaClient
from app.clients.exceptions import OllamaClientError
from app.models.analysis import AnalysisResult, DraftReport, FinishedReport
from app.services.llm_guard import validate_finished_report

logger = logging.getLogger("infraops.services.llm_service")

class LLMService:
    """
    Serviço que gerencia a geração de relatórios polidos pela LLM.
    Possui tolerância a falhas utilizando fallbacks estruturados baseados no rascunho.
    """

    def __init__(self, client: OllamaClient, enabled: bool = True) -> None:
        self.client = client
        self.enabled = enabled

    def generate_reports(
        self,
        prompts: Dict[str, str],
        fallback_reports: Dict[str, DraftReport],
        analysis_result: Optional[AnalysisResult] = None,
    ) -> Dict[str, FinishedReport]:
        """
        Para cada canal, envia o prompt ao cliente do Ollama e retorna o relatório final.
        Caso o Ollama falhe, absorve o erro e retorna o rascunho de fallback correspondente.
        
        Args:
            prompts: Dicionário mapeando canal para a string de prompt completa.
            fallback_reports: Dicionário mapeando canal para o DraftReport correspondente.
            
        Returns:
            Dicionário mapeando canal para o FinishedReport correspondente.
        """
        finished_reports: Dict[str, FinishedReport] = {}

        if not prompts:
            logger.info("Nenhum prompt foi fornecido para a geração de relatórios.")
            return finished_reports

        for channel, prompt in prompts.items():
            if not self.enabled:
                draft = fallback_reports.get(channel)
                finished_reports[channel] = FinishedReport(
                    channel=channel,
                    content=draft.raw_content if draft else "Relatório indisponível: fallback não encontrado.",
                    used_llm=False,
                    fallback_used=True,
                    fallback_reason="LLMDisabled: geração por LLM desabilitada por configuração.",
                    model=self.client.model,
                    generation_time_ms=0,
                )
                continue

            prompt_len = len(prompt)
            logger.info(
                "Iniciando polimento via LLM para o canal '%s'. Tamanho do Prompt: %d caracteres.",
                channel,
                prompt_len,
            )

            start_time = time.perf_counter()
            duration_ms: Optional[int] = None

            try:
                # 1. Enviar requisição para o cliente Ollama
                llm_response = self.client.generate(prompt)
                
                # 2. Medir tempo final de sucesso
                duration = time.perf_counter() - start_time
                duration_ms = int(duration * 1000)
                
                response_len = len(llm_response)
                logger.info(
                    "Sucesso na geração do relatório LLM para o canal '%s' em %d ms. Tamanho do Relatório: %d caracteres.",
                    channel,
                    duration_ms,
                    response_len,
                )

                candidate = FinishedReport(
                    channel=channel,
                    content=llm_response,
                    used_llm=True,
                    fallback_used=False,
                    fallback_reason=None,
                    model=self.client.model,
                    generation_time_ms=duration_ms
                )

                if analysis_result is not None and not validate_finished_report(
                    analysis_result,
                    candidate,
                ):
                    draft = fallback_reports.get(channel)
                    finished_reports[channel] = FinishedReport(
                        channel=channel,
                        content=draft.raw_content if draft else "Relatório indisponível: fallback não encontrado.",
                        used_llm=False,
                        fallback_used=True,
                        fallback_reason=(
                            "LLMGuardValidationError: resposta da LLM contradiz "
                            "campos autoritativos ou afirma ação sem evidência."
                        ),
                        model=self.client.model,
                        generation_time_ms=duration_ms,
                    )
                    logger.warning(
                        "LLM Guard rejeitou a resposta do canal '%s'; fallback aplicado.",
                        channel,
                    )
                else:
                    finished_reports[channel] = candidate

            except OllamaClientError as e:
                # 3. Medir tempo até a ocorrência da falha
                duration = time.perf_counter() - start_time
                duration_ms = int(duration * 1000)
                
                error_class_name = e.__class__.__name__
                logger.warning(
                    "Falha ao gerar relatório para o canal '%s' via LLM após %d ms. Erro: %s. Detalhes: %s. Iniciando fallback.",
                    channel,
                    duration_ms,
                    error_class_name,
                    str(e),
                )

                # Busca o relatório de fallback adequado
                draft = fallback_reports.get(channel)
                if draft is not None:
                    fallback_content = draft.raw_content
                    reason = f"{error_class_name}: {str(e)}"
                    logger.info(
                        "Fallback concluído com sucesso para o canal '%s' utilizando o DraftReport bruto.",
                        channel,
                    )
                else:
                    fallback_content = "Relatório indisponível: falha na LLM e fallback não encontrado."
                    reason = f"DraftReport not found for channel '{channel}'. Original error: {error_class_name}: {str(e)}"
                    logger.error(
                        "DraftReport de fallback ausente para o canal '%s'. Relatório marcado como indisponível.",
                        channel,
                    )

                finished_reports[channel] = FinishedReport(
                    channel=channel,
                    content=fallback_content,
                    used_llm=False,
                    fallback_used=True,
                    fallback_reason=reason,
                    model=self.client.model,
                    generation_time_ms=duration_ms
                )

        return finished_reports
