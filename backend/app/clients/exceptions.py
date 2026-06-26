class OllamaClientError(Exception):
    """Exceção base para erros do OllamaClient."""
    pass

class OllamaConnectionError(OllamaClientError):
    """Levantada quando houver problemas de conexão com o servidor local do Ollama."""
    pass

class OllamaTimeoutError(OllamaClientError):
    """Levantada quando a requisição para o Ollama estourar o limite de tempo (timeout)."""
    pass

class OllamaHTTPError(OllamaClientError):
    """Levantada quando o servidor do Ollama retornar um código HTTP de erro (diferente de 2xx)."""
    def __init__(self, message: str, status_code: int):
        super().__init__(message)
        self.status_code = status_code

class OllamaInvalidResponseError(OllamaClientError):
    """Levantada quando a resposta da API do Ollama não puder ser lida como JSON ou não contiver os campos esperados."""
    pass

class OllamaEmptyResponseError(OllamaClientError):
    """Levantada quando o Ollama retorna um campo response vazio ("")."""
    pass
