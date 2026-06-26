import logging
import time
import requests
from typing import Any, Dict
from app.clients.exceptions import (
    OllamaClientError,
    OllamaConnectionError,
    OllamaTimeoutError,
    OllamaHTTPError,
    OllamaInvalidResponseError,
    OllamaEmptyResponseError,
)

logger = logging.getLogger("infraops.clients.ollama")

class OllamaClient:
    """
    Cliente HTTP síncrono e desacoplado para se conectar à API local do Ollama.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "infraops-ai",
        timeout: int = 60,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.generate_url = f"{self.base_url}/api/generate"

    def generate(self, prompt: str) -> str:
        """
        Envia um prompt para o modelo Ollama e retorna a resposta gerada.
        
        Args:
            prompt: String contendo o prompt completo a ser enviado.
            
        Returns:
            A resposta gerada pelo modelo (apenas o campo 'response').
            
        Raises:
            OllamaTimeoutError: Se a requisição expirar.
            OllamaConnectionError: Se falhar a conexão com o servidor.
            OllamaHTTPError: Se o status de resposta for de erro (diferente de 2xx).
            OllamaInvalidResponseError: Se o JSON for inválido ou não contiver 'response'.
            OllamaEmptyResponseError: Se o campo 'response' retornado estiver vazio.
            OllamaClientError: Para outros erros inesperados.
        """
        payload: Dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        prompt_len = len(prompt)
        logger.info(
            "Iniciando chamada ao Ollama. Modelo: '%s', Tamanho do Prompt: %d caracteres.",
            self.model,
            prompt_len,
        )

        start_time = time.perf_counter()
        try:
            response = requests.post(
                self.generate_url,
                json=payload,
                timeout=self.timeout,
                stream=False
            )
            duration = time.perf_counter() - start_time
            
            # Tratamento de status HTTP
            if not (200 <= response.status_code < 300):
                logger.error(
                    "Erro HTTP recebido do Ollama: Status %d. Tempo de resposta: %.3f segundos.",
                    response.status_code,
                    duration,
                )
                raise OllamaHTTPError(
                    f"Erro HTTP do Ollama: {response.status_code} - {response.text}",
                    status_code=response.status_code,
                )

        except requests.exceptions.Timeout as e:
            duration = time.perf_counter() - start_time
            logger.error(
                "Timeout excedido na chamada ao Ollama após %.3f segundos. Detalhe: %s",
                duration,
                str(e),
            )
            raise OllamaTimeoutError(f"Timeout na conexão com o Ollama: {str(e)}") from e

        except requests.exceptions.ConnectionError as e:
            duration = time.perf_counter() - start_time
            logger.error(
                "Erro de conexão com o Ollama após %.3f segundos. Detalhe: %s",
                duration,
                str(e),
            )
            raise OllamaConnectionError(f"Falha ao conectar com o Ollama: {str(e)}") from e

        except OllamaHTTPError:
            # Propaga a exceção já levantada e logada
            raise

        except requests.exceptions.RequestException as e:
            duration = time.perf_counter() - start_time
            logger.error(
                "Erro genérico de requisição HTTP no Ollama após %.3f segundos. Detalhe: %s",
                duration,
                str(e),
            )
            raise OllamaClientError(f"Erro na requisição ao Ollama: {str(e)}") from e

        # Processar resposta JSON
        try:
            data = response.json()
        except ValueError as e:
            logger.error(
                "Falha ao desserializar JSON retornado pelo Ollama. Tempo de resposta: %.3f segundos. Detalhe: %s",
                duration,
                str(e),
            )
            raise OllamaInvalidResponseError(f"JSON inválido retornado pelo Ollama: {str(e)}") from e

        if not isinstance(data, dict) or "response" not in data:
            logger.error(
                "Campo 'response' ausente no JSON do Ollama. Tempo de resposta: %.3f segundos.",
                duration,
            )
            raise OllamaInvalidResponseError("Campo 'response' ausente no JSON de resposta do Ollama.")

        ollama_response = data["response"]
        
        # Resposta vazia
        if not ollama_response:
            logger.error(
                "Campo 'response' vazio recebido do Ollama. Tempo de resposta: %.3f segundos.",
                duration,
            )
            raise OllamaEmptyResponseError("O campo 'response' retornado pelo Ollama está vazio.")

        response_len = len(ollama_response)
        logger.info(
            "Chamada ao Ollama finalizada com sucesso. Tempo: %.3f segundos, Tamanho da Resposta: %d caracteres.",
            duration,
            response_len,
        )

        return ollama_response
