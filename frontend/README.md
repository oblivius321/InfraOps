# InfraOps Frontend (Dashboard React)

O **frontend** do InfraOps é um painel de controle administrativo e operacional em tempo real projetado para equipes NOC/SRE. Construído em **React 19** e empacotado com o **Vite**, ele foi desenhado para oferecer visualizações instantâneas do motor de alertas, controle de regras dinâmicas e logs detalhados de análise.

---

## 🎨 Interface e Estética Visual

Seguindo as diretrizes modernas de design web, o dashboard possui:
*   **Design Glassmorphism Moderno**: Uso de efeitos translúcidos, profundidade com sombras suaves e gradientes lineares harmônicos.
*   **Dark Mode Nativo**: Cores otimizadas para reduzir a fadiga visual em turnos operacionais noturnos.
*   **Micro-Animações**: Feedback tátil e transições fluidas no hover de cards, menus da sidebar e alertas.
*   **Renderização Sem Sobrecargas**: Os gráficos foram programados usando Canvas HTML5 nativo e SVGs otimizados criados programaticamente, evitando bibliotecas pesadas de terceiros e otimizando a performance.

---

## 📂 Organização das Páginas e Componentes

A estrutura de diretórios separa claramente as responsabilidades de visualização, layouts globais e chamadas de API:

*   [`src/main.jsx`](file:///c:/infraops-copilot/frontend/src/main.jsx) e [`src/App.jsx`](file:///c:/infraops-copilot/frontend/src/App.jsx): Inicialização do React, carregamento dos estilos globais e gerenciamento de rotas e abas ativas.
*   [`src/api.js`](file:///c:/infraops-copilot/frontend/src/api.js): Cliente HTTP centralizado que consome a API do backend FastAPI.
*   [`src/components/`](file:///c:/infraops-copilot/frontend/src/components): Componentes globais de UI:
    *   `Sidebar.jsx`: Painel lateral de navegação com transições CSS nativas.
    *   `Toast.jsx`: Componente de notificações rápidas para indicar status de salvamento ou erros da API.
*   [`src/pages/`](file:///c:/infraops-copilot/frontend/src/pages): Páginas completas encapsulando fluxos específicos:
    *   `Overview.jsx`: Visualização estatística geral, monitoramento de desempenho e taxas de mitigação de *alert fatigue*.
    *   `Alerts.jsx`: Lista em tempo real de alertas normalizados e dados originais brutos recebidos.
    *   `Incidents.jsx`: Detalhes dos incidentes correlacionados, exibindo a análise diagnóstica e a checklist recomendada pela LLM.
    *   `Settings.jsx`: Formulário para controle total das configurações da engine do backend, com salvamento e sincronização dinâmica instantânea.
    *   `Policies.jsx` & `Integrations.jsx` & `Automation.jsx`: Controle de roteamento, canais ativos e regras de automação.

---

## 🛠️ Boas Práticas de Programação Adotadas

A base de código do frontend prioriza legibilidade, performance e isolamento de estilos:

1.  **CSS Modules & Variáveis Globais**: Todo o estilo utiliza Vanilla CSS com a convenção de escopo local do CSS Modules ou isolamento semântico. Variaveis CSS (`var(--primary)`, etc.) são definidas no `:root` do [`src/index.css`](file:///c:/infraops-copilot/frontend/src/index.css) para facilitar a manutenção visual de temas.
2.  **Separação entre UI e Lógica de Rede**: As chamadas assíncronas ao backend são encapsuladas exclusivamente no módulo [`src/api.js`](file:///c:/infraops-copilot/frontend/src/api.js). Os componentes e páginas reagem apenas aos dados de retorno (`Promise`), sem lógica HTTP hardcoded nas telas.
3.  **Gerenciamento Reativo de Estado Eficiente**: Utilização adequada de hooks nativos do React como `useState` para controle local, `useEffect` para ciclos de vida assíncronos e tratamento defensivo para estados de carregamento (*loading*) e erro (*error boundary*).
4.  **Desenho Performático**: Utilização da API de Contexto 2D do Canvas HTML5 para plotar métricas ao longo do tempo. Isso reduz drasticamente o número de nós DOM na árvore do React, permitindo que a tela atualize em alta frequência sem gargalos de renderização.
5.  **Acessibilidade e Semântica**: Marcação HTML5 semântica (`<aside>`, `<main>`, `<section>`, `<nav>`, `<h1>`-`<h6>`) e inclusão de IDs descritivos únicos nos elementos para testes ponta a ponta automatizados.
