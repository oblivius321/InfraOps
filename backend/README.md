# InfraOps Backend (AIOps Engine)

O **backend** do InfraOps é o motor inteligente de processamento e orquestração de alertas de infraestrutura (AIOps Engine). Desenvolvido em Python com o framework de alta performance **FastAPI**, ele intercepta alertas brutos (como webhooks do Zabbix), aplica inteligência determinística para deduplicação e correlação de eventos, e opcionalmente gera diagnósticos enriquecidos usando LLMs locais (Ollama) antes de encaminhar relatórios de incidentes.

---

## 🏗️ Arquitetura e Organização do Código

A estrutura de diretórios foi projetada seguindo os princípios de modularidade, alta coesão e baixo acoplamento:

*   [`app/main.py`](file:///c:/infraops-copilot/backend/app/main.py): Ponto de entrada da aplicação. Configura o ciclo de vida do FastAPI, middlewares (CORS) e registra os roteadores.
*   [`app/store.py`](file:///c:/infraops-copilot/backend/app/store.py): Store determinístico *in-memory* thread-safe, projetado para latência sub-segundo. Gerencia o histórico de alertas e incidentes sem a sobrecarga de um banco de dados para ambientes de monitoramento em tempo real.
*   [`app/config.py`](file:///c:/infraops-copilot/backend/app/config.py): Centraliza as configurações do sistema lidas de variáveis de ambiente com validação pelo Pydantic.
*   [`app/routers/`](file:///c:/infraops-copilot/backend/app/routers): Camada de API HTTP que expõe endpoints de forma isolada:
    *   `webhooks.py`: Ingestão de alertas (Zabbix e genéricos).
    *   `alerts.py` & `incidents.py`: Consulta a eventos.
    *   `system.py`: Atualização dinâmica das configurações do motor.
*   [`app/engine/`](file:///c:/infraops-copilot/backend/app/engine): O core lógico do pipeline de processamento de alertas:
    *   `pipeline.py`: Orquestrador central que executa sequencialmente o fluxo de análise.
    *   `normalizer.py` & `validator.py`: Normaliza e valida campos dos alertas recebidos.
    *   `classifier.py` & `correlator.py`: Classifica incidentes e faz a correlação temporal para agrupar anomalias correlacionadas.
    *   `decision.py` & `policy.py`: Avalia riscos e direciona as ações com base em matrizes de política.
    *   `lifecycle.py`: Detecta o estado de ciclo de vida (ex: início de alerta vs. resolução automática ao receber um payload de "OK").
    *   `presentation/`: Formata relatórios rascunho (*DraftReports*) específicos para cada canal (Telegram, Teams, PDF, Dashboard).
*   [`app/services/`](file:///c:/infraops-copilot/backend/app/services): Integração com o Ollama (`LLMService`) para acionar o modelo de inteligência artificial de forma segura e assíncrona.
*   [`app/models/`](file:///c:/infraops-copilot/backend/app/models): Definição de schemas e contratos de dados usando Pydantic.

---

## ⚙️ O Pipeline de Processamento de Alertas

Quando um alerta entra no motor, ele passa obrigatoriamente por 11 etapas coordenadas pelo [`app/engine/pipeline.py`](file:///c:/infraops-copilot/backend/app/engine/pipeline.py):

```mermaid
graph TD
    A[Alerta Recebido] --> B[1. Normalizer]
    B --> C[2. Validator Pydantic]
    C --> D[3. Classifier & Lifecycle]
    D --> E[4. Correlator Temporal]
    E --> F[5. Context Builder]
    F --> G[6. Decision Engine]
    G --> H[7. Cryptographic Checksums]
    H --> I[8. Policy Engine]
    I --> J[9. Presentation Engine]
    J --> K[10. Prompt Builder]
    K --> L[11. LLM Service Ollama]
    L --> M[Relatório Final Gerado]
```

1.  **Normalização & Validação**: Limpa payloads variantes e valida a estrutura de dados.
2.  **Detecção de Ciclo de Vida**: Reconhece se o alerta é um novo problema ou se resolve um incidente já aberto (*Auto-Acknowledge*).
3.  **Correlação & Deduplicação**: Alertas idênticos ou que ocorram em uma mesma janela temporal e máquina são agrupados sob o mesmo incidente raiz para evitar a temida *alert fatigue*.
4.  **Auditoria com Checksums**: Cada resultado gera dois hashes criptográficos SHA-256 (`content_checksum` e `execution_checksum`), permitindo auditar se houve alteração na execução ou nos dados originais.
5.  **LLM Enrichment**: Se habilitada nas configurações, a LLM local executa o prompt específico para dar um parecer técnico de causa raiz, plano de ação e checklist de resolução.

---

## 🛠️ Boas Práticas de Programação Adotadas

O desenvolvimento do backend segue padrões estritos de arquitetura de software e qualidade de código:

1.  **Tipagem Estática e Hints**: Todo o código faz uso intensivo dos type hints do Python (`typing`), garantindo autocompletação precisa, fácil refatoração e verificação estática de tipos (ex: MyPy).
2.  **Validação na Borda (Parse, Don't Validate)**: O motor valida e rejeita payloads corrompidos logo na entrada utilizando **Pydantic v2**, garantindo que nenhum dado inconsistente navegue pelas camadas internas.
3.  **Injeção de Dependências & Isolamento**: Componentes de rede, como o cliente HTTP do Ollama (`OllamaClient`), são isolados em classes específicas com configurações dinâmicas injetadas na inicialização.
4.  **Thread-Safety no Store**: O repositório in-memory (`store.py`) gerencia acessos concorrentes usando travas de controle (`threading.Lock`), prevenindo condições de corrida (*race conditions*) em acessos assíncronos FastAPI.
5.  **Exceções Modulares**: Falhas no processamento não quebram o fluxo inteiro. Exceções personalizadas (`ValidationError`, `ClientError`) são capturadas especificamente e retornam códigos HTTP semânticos (400, 401, 500) com mensagens limpas.
6.  **Arquitetura Testável**: A separação lógica do pipeline facilita a criação de testes de unidade e integração. A suíte de testes em `tests/` utiliza o framework `pytest` e está configurada para medição de cobertura de código.
