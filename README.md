# InfraOps

> Motor determinístico e inteligente para centralização, triagem e resolução de alertas de infraestrutura (AIOps).

**InfraOps** é uma plataforma moderna projetada para equipes SRE (Site Reliability Engineering) e NOC. Ela atua como um hub inteligente que intercepta webhooks do Zabbix (ou outras fontes), normaliza os eventos, aplica regras de deduplicação e correlação temporais, e (opcionalmente) aciona LLMs locais via Ollama para analisar a raiz do problema e gerar checklists de resolução, antes de rotear os incidentes contextualizados para canais como Telegram e Microsoft Teams.

## 🚀 Arquitetura e Tech Stack

O projeto é dividido em um motor backend ultra-rápido e um painel de controle front-end reativo:
- **Backend**: Python, **FastAPI**, Pydantic (Validação rigorosa). Store determinístico in-memory para processamento sub-segundo.
- **Frontend**: **React 19** + **Vite**, CSS Modules (Design Glassmorphism Moderno, Dark Mode nativo). Sem dependências pesadas de bibliotecas de UI — apenas Canvas nativo e SVGs desenhados à mão para máxima performance nos gráficos.
- **AI / LLM**: Integração nativa com **Ollama** para execução de modelos locais (garantindo privacidade total de arquitetura).

## ✨ Principais Funcionalidades

- **Deduplicação & Correlação**: Janelas de tempo configuráveis para agrupar anomalias e mitigar a temida *alert fatigue* (chuva de alertas).
- **Auto-Acknowledge Dinâmico**: Reconhece e resolve incidentes automaticamente assim que o sistema de origem emite um payload "OK".
- **Integração Zabbix**: Autenticação nativa via header `X-InfraOps-Token`.
- **Roteamento Inteligente**: Matrizes de política para disparar eventos em Microsoft Teams ou Telegram com base na pontuação de risco calculada no voo.
- **Dashboard React**: Interface Single-Page robusta com controle total em tempo real da engine (aba de Settings com persistência e configurações de ambiente completas).

## 🛠️ Como Executar o Projeto Localmente

### Pré-requisitos
- Python 3.12+ (Recomenda-se uso de ambiente virtual)
- Node.js 20+ e `npm`

### 1. Subindo a API Backend (FastAPI)
```bash
# Na raiz do projeto, instale as dependências
pip install -r requirements.txt -r requirements-dev.txt

# Inicie o servidor FastAPI (A API será servida na porta 8001)
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

### 2. Subindo o Dashboard Frontend (React)
Abra uma segunda aba no seu terminal:
```bash
cd frontend
npm install
npm run dev
```
Acesse `http://localhost:5173` no seu navegador para abrir o Dashboard InfraOps.

### 3. Simulando Alertas (Para Testes)
Para ver o painel e os gráficos ganharem vida sem precisar de uma infraestrutura Zabbix real disparando alertas, utilize nosso utilitário de *mock*:
```bash
# A partir da raiz do projeto, execute:
python scripts/populate_dashboard.py
```
Isso injetará payloads contendo incidentes clássicos (CPU alta, disco cheio) diretamente no webhook da API local.

## 📦 Deploy com Docker
A plataforma possui suporte nativo para containerização. Consulte `docs/deploy_docker.md` para instruções de `docker-compose`.
