# InfraOps Containerization (Docker Environment)

O diretório **docker** centraliza todas as configurações de conteinerização do ecossistema InfraOps. Ele encapsula o backend FastAPI, gerencia variáveis de ambiente e possibilita a rápida implantação em ambientes de desenvolvimento ou produção através do Docker e Docker Compose, garantindo isolamento de dependências e segurança operacional.

---

## 📄 Arquivos e Configurações

*   [`docker/Dockerfile`](file:///c:/infraops-copilot/docker/Dockerfile): Arquivo de especificação para construir a imagem de container da API Python FastAPI.
*   [`docker/docker-compose.yml`](file:///c:/infraops-copilot/docker/docker-compose.yml): Orquestrador multicontainer que define o serviço, volumes, rede virtual privada e políticas de segurança dos ambientes.
*   [`docker/Modelfile`](file:///c:/infraops-copilot/docker/Modelfile): Arquivo de blueprint para carregar, configurar parâmetros de amostragem (como temperatura e tamanho de contexto) e injetar prompts de sistema customizados em instâncias locais da inteligência artificial no Ollama.

---

## 🔒 Boas Práticas de Segurança e Containerização Adotadas

A configuração Docker do InfraOps foi planejada seguindo guias estritos de segurança e boas práticas para containers em produção:

### 1. Princípio do Menor Privilégio (*Least Privilege*)
*   **Usuário Não-Root**: O `Dockerfile` cria explicitamente um grupo e um usuário de sistema (`infraops`) sem senha e sem shell interativo (`/usr/sbin/nologin`). A instrução `USER infraops` garante que a aplicação FastAPI execute sem privilégios administrativos, mitigando ataques de quebra de container (*container breakout*).
*   **Impedimento de Escalação**: No `docker-compose.yml`, configuramos a flag de segurança `security_opt: - no-new-privileges:true`. Isso previne que processos filhos do container adquiram privilégios adicionais por meio de binários setuid/setgid.
*   **Drop de Capabilities**: Declaramos `cap_drop: - ALL` no Compose. O container descarta todas as permissões especiais do kernel Linux que não são necessárias para um servidor web convencional.

### 2. Otimização de Imagem (*Slim & Clean*)
*   **Imagem Base Leve**: O container utiliza `python:3.13-slim` como imagem pai, reduzindo o tamanho de armazenamento e o número de vulnerabilidades conhecidas (CVEs) em comparação com as imagens Debian completas.
*   **Sem Lixo de Cache**: As variáveis de ambiente `PYTHONDONTWRITEBYTECODE=1` (evita escrita de arquivos `.pyc`) e `PIP_NO_CACHE_DIR=1` (evita cache de pacotes no pip) garantem imagens minimalistas e builds reproduzíveis.

### 3. Resiliência e Monitoramento de Saúde
*   **Healthcheck Nativo**: O compose implementa uma verificação de saúde períodica (`healthcheck`). Em vez de depender do utilitário `curl` (que muitas vezes é removido por segurança de imagens minimalistas), usamos um script inline leve em Python (`urllib.request`) para validar se o endpoint `/health` do FastAPI está respondendo adequadamente na porta `8000`.
*   **Política de Reinicialização**: Configurado como `restart: unless-stopped`, o container reinicia automaticamente se o serviço da API falhar inesperadamente.

### 4. Redes Isoladas
*   **Rede Isolada Dedicada**: O serviço é conectado a uma rede virtual bridge chamada `infraops-net`. Isso isola os containers de outras redes do host.
*   **Host Gateway Link**: A configuração `extra_hosts: - "host.docker.internal:host-gateway"` é declarada para que o container backend da API consiga se comunicar facilmente com um serviço do Ollama rodando localmente na máquina host externa ao Docker.
