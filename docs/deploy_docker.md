# Deploy do InfraOps com Docker

Este guia executa somente a API do InfraOps. PostgreSQL, Grafana, RAG,
Telegram e um container Ollama não fazem parte desta stack.

## 1. Preparar as variáveis de ambiente

No Linux:

```bash
cp .env.example .env
```

No PowerShell:

```powershell
Copy-Item .env.example .env
```

Revise o arquivo `.env` antes do deploy. Para proteger o webhook, gere um
segredo forte e preencha `ZABBIX_WEBHOOK_TOKEN`. O segredo não deve ser
incluído no Git, no Compose ou na documentação.

## 2. Build e inicialização

```bash
docker compose build
docker compose up -d
```

Verifique o estado:

```bash
docker compose ps
docker logs -f infraops-api
```

O container executa como usuário não-root e inicia:

```text
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 3. Healthcheck

```bash
curl http://localhost:8000/health
```

Resposta esperada:

```json
{"status":"ok","engine":"running"}
```

O healthcheck do Compose usa `urllib` do próprio Python, sem instalar `curl`
na imagem.

## 4. Testar o webhook

Execute no host, com Python e as dependências de desenvolvimento instaladas:

```bash
python scripts/test_zabbix_webhook.py \
  scripts/sample_zabbix_payloads/problem_disk.json \
  --url http://localhost:8000/webhooks/zabbix
```

Se `ZABBIX_WEBHOOK_TOKEN` estiver configurado:

```bash
python scripts/test_zabbix_webhook.py \
  scripts/sample_zabbix_payloads/problem_disk.json \
  --url http://localhost:8000/webhooks/zabbix \
  --token SEU_TOKEN
```

## 5. Executar sem Ollama

Configure:

```dotenv
LLM_ENABLED=false
```

A Engine continua processando os alertas e retorna os DraftReports
determinísticos por meio do fallback. Nenhuma chamada ao Ollama é realizada.

## 6. Usar Ollama externo

`localhost` dentro de `infraops-api` aponta para o próprio container, não para
a VPS. Se o Ollama estiver instalado diretamente no host Linux, prefira:

```dotenv
OLLAMA_BASE_URL=http://IP_DA_VPS:11434
OLLAMA_MODEL=infraops-ai
OLLAMA_TIMEOUT=60
LLM_ENABLED=true
```

Exemplo:

```dotenv
OLLAMA_BASE_URL=http://192.0.2.10:11434
```

O Ollama precisa escutar em uma interface acessível pelo container e o
firewall deve permitir somente as origens necessárias. Não exponha a porta
11434 publicamente sem controle de rede.

O Compose inclui:

```yaml
extra_hosts:
  - "host.docker.internal:host-gateway"
```

Assim, Docker Engine recente em Linux também pode usar:

```dotenv
OLLAMA_BASE_URL=http://host.docker.internal:11434
```

Em ambientes Portainer ou Docker mais heterogêneos, o IP privado da VPS tende
a ser a opção mais previsível. Futuramente, um Ollama em container poderá
entrar na mesma rede `infraops-net`, sem exigir alterações na aplicação.

## 7. Deploy no Portainer

1. Abra **Stacks** e selecione **Add stack**.
2. Defina um nome, por exemplo `infraops`.
3. Use um repositório Git contendo o projeto ou envie os arquivos necessários
   para que o contexto de build inclua `Dockerfile`, `app/` e
   `requirements.txt`.
4. Use o conteúdo de `docker-compose.yml`.
5. Disponibilize um arquivo `.env` baseado em `.env.example` ou configure as
   variáveis da Stack:
   `APP_ENV`, `LOG_LEVEL`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL`,
   `OLLAMA_TIMEOUT`, `LLM_ENABLED` e `ZABBIX_WEBHOOK_TOKEN`.
6. Nunca cole o token diretamente no Compose versionado.
7. Clique em **Deploy the stack**.
8. Confirme que `infraops-api` aparece como `healthy` e consulte os logs.

Como o serviço usa `build: .`, uma Stack colada isoladamente no editor precisa
ter acesso aos arquivos do projeto. Para produção, uma Stack baseada no
repositório Git é a forma mais simples e reproduzível.

## 8. Apontar o Zabbix

Configure o Media Type/Webhook do Zabbix para:

```text
http://IP_DA_VPS:8000/webhooks/zabbix
```

Quando o token estiver habilitado, envie:

```text
X-InfraOps-Token: SEU_TOKEN
```

Veja também [zabbix_media_type.md](zabbix_media_type.md).

Restrinja a porta 8000 no firewall para os IPs do Zabbix, proxy reverso ou
rede administrativa. Para exposição pública, coloque a API atrás de um proxy
HTTPS; o Compose atual publica HTTP diretamente.

## 9. Atualização e parada

```bash
docker compose build --pull
docker compose up -d
docker compose down
```

## Limitações atuais

- A stack contém somente a API.
- Ollama não é iniciado pelo Compose.
- A API é publicada em HTTP; TLS deve ser fornecido por proxy reverso.
- Não há persistência de dados.
- O healthcheck valida disponibilidade HTTP, não a saúde do Ollama.
- Com Ollama lento, a requisição permanece síncrona até o timeout configurado.
