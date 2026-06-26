# InfraOps 🚀 (AIOps Engine & Dashboard)

> Um guia extremamente simples, detalhado e à prova de falhas para você instalar, rodar e integrar o **InfraOps** nos seus próprios projetos de monitoramento de infraestrutura!

---

## 🛠️ O que é o InfraOps? (Explicado de Forma Simples)
Imagine que você tem servidores rodando e, de repente, o disco enche ou a CPU bate 100%. Sistemas tradicionais de monitoramento (como o **Zabbix**) detectam isso e começam a mandar dezenas de mensagens e e-mails repetidos. Isso causa a chamada **"fadiga de alertas"** (você recebe tantos alertas repetidos que acaba ignorando ou silenciando o canal, perdendo incidentes graves).

O **InfraOps** resolve exatamente isso:
1. **Centraliza**: Recebe todos esses alertas crus em um único lugar.
2. **Deduplica e Agrupa (Correlação)**: Junta alertas repetidos do mesmo servidor em uma janela de tempo configurável, tratando-os como um único incidente ativo.
3. **Analisa com IA Local**: Usa uma **Inteligência Artificial local (Ollama)** para ler o erro, deduzir a causa raiz histórica e gerar um passo a passo (checklist) exato de como resolver.
4. **Notifica**: Envia o alerta limpo, mastigado e enriquecido direto para o seu **Telegram** ou **Microsoft Teams**.
5. **Dashboard visual**: Exibe tudo em um painel Glassmorphism moderno e de alta performance.

---

## 📋 Passo a Passo para Rodar no seu Computador (Do Zero)

Siga rigorosamente as etapas abaixo para colocar o projeto para funcionar localmente:

### Passo 1: Baixar o Código do Repositório
Abra o seu terminal (Prompt de Comando, PowerShell ou Terminal do Linux) e clone o projeto:
```bash
git clone https://github.com/oblivius321/InfraOps.git
cd InfraOps
```

---

### Passo 2: Instalar e Configurar o Ollama (A Inteligência Artificial)
O InfraOps usa o **Ollama** para rodar IAs localmente, garantindo privacidade total de dados e custo zero (sem necessidade de chaves de API pagas como OpenAI).

1. Baixe e instale o Ollama para o seu sistema operacional em: [ollama.com](https://ollama.com)
2. Certifique-se de que o aplicativo do Ollama está aberto e rodando no seu computador (verifique o ícone na barra de tarefas).
3. Abra o seu terminal e baixe o modelo de IA recomendado rodando o seguinte comando:
   ```bash
   ollama pull llama3
   ```
   *(Nota: Se o seu computador for mais modesto ou não possuir placa de vídeo dedicada, baixe modelos super leves como `phi3` ou `gemma:2b` rodando `ollama pull phi3` ou `ollama pull gemma:2b`).*

---

### Passo 3: Criar e Configurar o Arquivo `.env` (Configurações)
O backend precisa ler as credenciais e parâmetros de ambiente.
1. Navegue até a pasta `backend/`.
2. Duplique o arquivo `.env.example` e renomeie a cópia criada para `.env`.
3. Abra o arquivo `.env` com qualquer editor de texto (VS Code, Bloco de Notas) e preencha as variáveis de acordo com o que você precisa:
   *   `LLM_ENABLED=true` (Mantenha `true` para usar a IA que baixou no passo anterior).
   *   `OLLAMA_BASE_URL=http://localhost:11434` (Deixe assim se o Ollama estiver rodando na mesma máquina).
   *   `OLLAMA_MODEL=llama3` (Mude aqui se você baixou outro modelo, como `phi3`).
   *   `ZABBIX_WEBHOOK_TOKEN=sua_senha_secreta_aqui` (Defina uma chave alfanumérica de sua escolha. Ela servirá como senha para o Zabbix conseguir enviar alertas com segurança para sua API).

---

### Passo 4: Instalar as Dependências e Rodar o Backend (A API)
O cérebro do InfraOps é escrito em Python e FastAPI.
1. Certifique-se de ter o **Python 3.12 ou superior** instalado na sua máquina.
2. Na pasta raiz do projeto (`InfraOps/`), execute os seguintes comandos no terminal:
   ```bash
   # 1. Instalar as dependências do servidor backend
   pip install -r backend/requirements.txt -r backend/requirements-dev.txt
   
   # 2. Iniciar o servidor de desenvolvimento
   python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8001
   ```
3. Perfeito! O backend agora está rodando em `http://127.0.0.1:8001`. 
4. Você pode visualizar a documentação interativa de todos os endpoints disponíveis abrindo o navegador em: [http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs).

---

### Passo 5: Rodar o Frontend (O Painel do Dashboard)
O painel de monitoramento é construído em React + Vite.
1. Certifique-se de ter o **Node.js (versão 20 ou superior)** instalado.
2. Abra um **segundo terminal** (não feche o terminal do backend!) e acesse a pasta `frontend/`:
   ```bash
   cd frontend
   
   # 1. Instalar as dependências do painel
   npm install
   
   # 2. Executar o servidor do painel react
   npm run dev
   ```
3. O terminal exibirá um link local, geralmente [http://localhost:5173](http://localhost:5173). Abra-o no seu navegador!
4. O Dashboard do InfraOps estará totalmente visível e ativo na sua tela.

---

## ⚡ Como Integrar com as suas Próprias Aplicações e Projetos

O InfraOps é agnóstico e altamente flexível. Veja abaixo como conectá-lo ao seu fluxo operacional:

### Cenário A: Integrando com Alertas do Zabbix (Produção)
Se você já usa o Zabbix para monitorar sua infraestrutura de TI:
1. No painel do seu Zabbix, vá em **Administration** -> **Media Types** -> **Create media type**.
2. Mude o tipo (Type) para **Webhook**.
3. Defina a URL da requisição apontando para a sua API do InfraOps:
   `http://SEU_IP_DO_BACKEND:8001/webhooks/zabbix`
4. Crie um parâmetro de Header customizado na requisição HTTP:
   *   Nome do Header: `X-InfraOps-Token`
   *   Valor: A senha secreta que você escolheu no arquivo `.env` do backend (`ZABBIX_WEBHOOK_TOKEN`).
5. Configure o payload do Webhook mapeando os campos do Zabbix (como `{EVENT.ID}`, `{TRIGGER.ID}`, `{HOST.NAME}`, `{EVENT.SEVERITY}`, `{EVENT.STATUS}`). O InfraOps traduzirá isso automaticamente em tempo de execução.

### Cenário B: Integrando com qualquer Script Pessoal ou Sistema Próprio
Se você tem um script Python, Node, Bash ou qualquer outro sistema e quer enviar um alerta personalizado:

Envie uma requisição HTTP **POST** para `http://localhost:8001/process` enviando o seguinte JSON no corpo da mensagem:
```json
{
  "event_id": "999888",
  "resource": "Meu-Servidor-Apache-01",
  "metric": "Percentual de Memória Livre",
  "value": "3.5%",
  "severity": "CRITICAL",
  "timestamp": "2026-06-26T11:15:00Z",
  "message": "Memória RAM crítica. Risco iminente de travamento por Out-Of-Memory (OOM)."
}
```

---

## 🧪 Quer apenas testar sem instalar o Zabbix? (Modo Simulado)

Você não precisa de uma infraestrutura real com Zabbix ativo para testar e ver o poder do InfraOps! Criamos um script que simula o comportamento de alertas reais:

1. Deixe o backend (Passo 4) e o frontend (Passo 5) rodando normalmente.
2. Abra um **terceiro terminal** na pasta raiz do projeto e execute:
   ```bash
   python backend/scripts/populate_dashboard.py
   ```
3. O script começará a enviar múltiplos payloads artificiais para o webhook da API local (alertas clássicos de CPU estourada, banco de dados travado, falha de ping).
4. Volte na aba do navegador onde o Dashboard está aberto (`http://localhost:5173`). Os gráficos de radar, histórico de métricas e as resoluções enriquecidas pela IA do Ollama começarão a aparecer na hora!

---

## 🐳 Implantando tudo de Forma Rápida com Docker
Não quer configurar ambientes de desenvolvimento local, Python ou Node manualmente? Use o Docker Compose:

1. Vá até a pasta raiz e monte os containers isolados com o comando:
   ```bash
   docker compose -f docker/docker-compose.yml up --build -d
   ```
2. O backend iniciará na porta padrão `8000`.
3. (Opcional) Você pode ler mais detalhes das boas práticas aplicadas e das políticas de segurança na pasta [`docker/README.md`](file:///c:/infraops-copilot/docker/README.md).

---

## 💡 Dicas Importantes e Boas Práticas para o seu Projeto
*   **Aba "Settings" no Painel**: Você pode habilitar/desabilitar a IA e alterar o tempo de expiração de agrupamento de alertas (Deduplicação) diretamente pela interface visual, sem precisar reiniciar o servidor backend!
*   **Redução de Custo de Hardware**: Modelos muito grandes de IA exigem muita memória RAM e placa gráfica (GPU). Para uso doméstico ou em servidores de testes menores, modelos de **1.5b ou 3b** parâmetros (como `qwen2:1.5b` ou `phi3`) respondem muito rápido e oferecem uma assertividade fantástica.
*   **Segurança de Produção**: Nunca adicione chaves reais de autenticação no arquivo `.env.example` e certifique-se de que o arquivo `.env` gerado no Passo 3 está no arquivo `.gitignore` para não subir acidentalmente para repositórios públicos.
