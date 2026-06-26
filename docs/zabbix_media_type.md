# Guia de Configuração: Zabbix Webhook Media Type

Este documento fornece as instruções técnicas passo a passo para integrar uma instância real do **Zabbix** com o **InfraOps** por meio de um Webhook Customizado.

---

## 1. Visão Geral da Integração

O Zabbix enviará alertas de incidentes (PROBLEMS) e resoluções (RESOLVED) disparando requisições HTTP POST contra o motor do InfraOps. A Engine fará a normalização dos dados, classificação de categoria de infraestrutura, tomada de decisão, verificação de políticas de risco e encaminhará os rascunhos para a LLM local retornar o relatório polido.

* **Endpoint de Webhook (Externo):** `http://<SEU_SERVIDOR>:8000/webhooks/zabbix`
* **Método HTTP:** `POST`
* **Header de Conteúdo:** `Content-Type: application/json`
* **Header de Autenticação (Opcional):** `X-InfraOps-Token: <SEU_TOKEN>`
* **Nota de Endpoint Interno:** O endpoint `/process` continua ativo apenas para chamadas locais/internas diretas com payloads limpos no formato `AlertInput`.

---

## 2. Configurando o Token de Segurança

Para proteger seu webhook na internet, configure o token no servidor do InfraOps via arquivo `.env` ou variável de ambiente:
```bash
ZABBIX_WEBHOOK_TOKEN=meu-token-secreto-zabbix
```
Se configurada, toda requisição disparada pelo Zabbix precisará enviar o header `X-InfraOps-Token: meu-token-secreto-zabbix`. Se omitida ou vazia, o endpoint aceitará requisições de forma livre.

---

## 3. Passo a Passo no Zabbix

### Passo A: Criar o Media Type (Webhook)
1. Acesse a interface web do seu Zabbix.
2. Navegue até **Administration** ➔ **Media types**.
3. Clique em **Create media type** no canto superior direito.
4. Preencha as propriedades básicas:
   - **Name:** `InfraOps Webhook`
   - **Type:** `Webhook`
5. Na tabela de **Parameters**, declare os seguintes mapeamentos chave-valor (exemplo padrão do Zabbix):

| Parameter | Value |
| :--- | :--- |
| `source` | `zabbix` |
| `event_id` | `{EVENT.ID}` |
| `event_name` | `{EVENT.NAME}` |
| `event_status` | `{EVENT.STATUS}` |
| `event_severity` | `{EVENT.SEVERITY}` |
| `event_date` | `{EVENT.DATE}` |
| `event_time` | `{EVENT.TIME}` |
| `event_tags` | `{EVENT.TAGS}` |
| `host` | `{HOST.NAME}` |
| `host_ip` | `{HOST.IP}` |
| `trigger` | `{TRIGGER.NAME}` |
| `trigger_severity` | `{TRIGGER.SEVERITY}` |
| `operational_data` | `{EVENT.OPDATA}` |
| `item_name` | `{ITEM.NAME}` |
| `item_value` | `{ITEM.VALUE}` |
| `recovery_time` | `{EVENT.RECOVERY.TIME}` |
| `recovery_date` | `{EVENT.RECOVERY.DATE}` |

6. Preencha os campos de requisição:
   - **URL:** `http://<IP_OU_HOST_DO_INFRAOPS>:8000/webhooks/zabbix`
   - **HTTP Headers:**
     - `Content-Type: application/json`
     - *(Opcional)* `X-InfraOps-Token: meu-token-secreto-zabbix` (se configurado)
7. Clique em **Add** para salvar o Media Type.

> [!TIP]
> Caso alguma macro (como `{ITEM.NAME}`) não esteja disponível na sua versão ou template específico do Zabbix, a chave correspondente pode ser omitida do payload. O mapper do InfraOps é tolerante e absorve chaves ausentes de forma transparente.

---

### Passo B: Associar o Media Type ao Usuário do NOC/SRE
1. Navegue até **Administration** ➔ **Users**.
2. Selecione o usuário que receberá as notificações de alerta (ex: `Admin` ou crie um usuário de NOC dedicado).
3. Vá até a aba **Media**.
4. Clique em **Add**:
   - **Type:** `InfraOps Webhook`
   - **Send to:** `infraops` (pode ser qualquer string descritiva)
   - Marque os níveis de severidades que devem ser repassados e clique em **Add** para salvar a mídia.
5. Salve o cadastro do Usuário.

---

### Passo C: Criar a Action de Alerta
1. Navegue até **Configuration** (ou **Alerts** em versões Zabbix 6.x+) ➔ **Actions** ➔ **Trigger actions**.
2. Clique em **Create action**:
   - **Name:** `Send alerts to InfraOps`
3. Na aba **Operations**, configure:
   - **Operations:** Adicione uma operação para enviar mensagem ao usuário NOC configurado no *Passo B*, utilizando apenas a mídia `InfraOps Webhook`.
   - **Recovery operations:** *(Opcional)* Adicione uma operação similar para notificar resoluções de problemas.
4. Clique em **Add** para salvar a Action.

---

## 4. Comandos de Verificação Local (CLI)

### Subindo a API do InfraOps
No servidor do InfraOps:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Testando com um Payload Local Estático
Envia um payload fictício de problema de disco para o endpoint de webhook:
```bash
python scripts/test_zabbix_webhook.py scripts/sample_zabbix_payloads/problem_disk.json
```

### Testando com Autenticação de Token Ativada
```bash
python scripts/test_zabbix_webhook.py scripts/sample_zabbix_payloads/problem_disk.json --token meu-token-secreto-zabbix
```
