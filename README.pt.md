# AI FDE: O Forward Deployed Engineer e Arquiteto de IA Agêntica

## UnderCover Agent: a plataforma de seguro viagem

![Um alienígena disfarçado entra numa fila de viajantes](assets/undercover.jpg)

Bem-vindo ao projeto comercial mais substancial que já fiz em qualquer curso! Vamos trabalhar nele ao longo da jornada de 3 semanas, culminando num capstone verdadeiramente de nível enterprise.

Este é o repositório que acompanha o curso. A UnderCover é uma seguradora de viagem fictícia. Ao longo das três semanas construímos a plataforma de sinistros e um agente de IA que trata sinistros, e na Semana 3 implantamos tudo na AWS.

_Se você estiver no VS Code ou no Cursor, clique com o botão direito em `README.md` no Explorer à esquerda e escolha **Open Preview** para ver a formatação._

## Links importantes

- Minha grade de cursos na Udemy: [edwarddonner.com/curriculum](https://edwarddonner.com/curriculum)
- Os [materiais](https://edwarddonner.com/2026/10/14/ai-fde-the-forward-deployed-engineer-agentic-ai-architect/) do curso
- Meu avatar digital, que responde perguntas frequentes sobre meus cursos: [edwarddonner.com/avatar](https://edwarddonner.com/avatar)

E, caso ainda não tenha ouvido o suficiente de mim, ficaria muito feliz se você considerasse conectar ou seguir no [LinkedIn](https://www.linkedin.com/in/eddonner/) ou se inscrever no [YouTube](https://youtube.com/@edward.donner).

## Sobre custos de API

Embora cerca de US$ 10 em gastos com API seja típico neste curso, há alternativas gratuitas para tudo. A maioria dos labs tem uma versão gratuita cujo nome termina em `free`, os passos de instalação incluem um agente de codificação gratuito e, na Semana 3, a rota gratuita usa o Render no lugar da AWS.

## Ajuda imediata

Basta perguntar ao seu agente de codificação (Cursor, Claude Code, etc.). Ele está preparado com conhecimento completo do curso, dos labs e deste projeto e pode ajudar!

## Compartilhar seu trabalho

Adoraria ver o que você construiu! Compartilhe com um pull request para `community_contributions`. Os passos para isso, e para puxar o código mais recente, estão em [guides/for_agents/AGENT_GIT_GUIDE.md](guides/for_agents/AGENT_GIT_GUIDE.md), e seu agente de codificação pode guiá-lo.

## A jornada

A Semana 1 Dia 1 está na pasta `setup/` e a Semana 1 Dia 2 em `labs/`. A partir da Semana 1 Dia 3 trabalhamos em todo o repositório. Os passos de instalação de cada dia estão em [setup/INSTRUCTIONS.md](setup/INSTRUCTIONS.md), e a pasta [guides](guides/) tem guias de linha de comando, git, Python e outros fundamentos se quiser revisar.

### Mudar para a minha versão

Você pode seguir o curso inteiro na branch `main` com sua própria build, sem nunca trocar de branch. Em cada dia em que construímos o produto com um agente de codificação, minha versão está em duas branches:

- `week1day5-start` e assim por diante: minha build até ali, com o brief do dia em `docs/`
- `week1day5-end` e assim por diante: minha build ao final do dia

Mude com `git checkout`, por exemplo `git checkout week1day5-end`. Se continuar com sua própria build, copie o brief do dia de `labs/` para `docs/` você mesmo, por exemplo `labs/week1day5_product_HARNESS.md` para `docs/HARNESS.md`.

Faça commit das suas alterações antes de trocar de branch. O arquivo `.env` não está no git, então permanece como está ao trocar.

### Semana 1: Torne-se um AI Engineer

**Dia 1: Caminho para FDE**
- O Colab de abertura: [Instant gratification](https://colab.research.google.com/drive/1tyDDXRnhdZll3dLpwuo_r3viQL4FzUwo?usp=sharing)
- [setup/setup.ipynb](setup/setup.ipynb): o mesmo notebook no seu computador, com sua chave num arquivo `.env`
- [setup/INSTRUCTIONS.md](setup/INSTRUCTIONS.md): instalar as ferramentas e clonar este repositório

**Dia 2: LLMs de fronteira e agentes**
- Lab: [labs/week1day2.ipynb](labs/week1day2.ipynb), ou [labs/week1day2free.ipynb](labs/week1day2free.ipynb) com modelos gratuitos

**Dia 3: Agentes de codificação e ADLC**
- Instalar um agente de codificação: [setup/INSTRUCTIONS.md](setup/INSTRUCTIONS.md#week-1-day-3)
- Seu agente de codificação constrói o piloto na `main` a partir dos documentos em [docs/](docs/)
- Minha build: `git checkout week1day3-end`

**Dia 4: Open source, local, custo de tokens**
- Lab: [labs/week1day4.ipynb](labs/week1day4.ipynb), ou [labs/week1day4free.ipynb](labs/week1day4free.ipynb) com modelos gratuitos, ou [labs/week1day4cpu.ipynb](labs/week1day4cpu.ipynb) para computador sem GPU

**Dia 5: Harness Engineering**
- Para começar da minha build: `git checkout week1day5-start`
- Lab 1: [labs/week1day5_lab1.ipynb](labs/week1day5_lab1.ipynb), Claude Agent SDK
- Lab 2: [labs/week1day5_lab2.ipynb](labs/week1day5_lab2.ipynb), Deep Agents, ou [labs/week1day5_lab2free.ipynb](labs/week1day5_lab2free.ipynb) com modelos gratuitos
- Brief do produto: [labs/week1day5_product_HARNESS.md](labs/week1day5_product_HARNESS.md), copiado para `docs/HARNESS.md`
- Minha build: `git checkout week1day5-end`

### Semana 2: Torne-se um AI Architect

**Dia 1: Arquitetura de agentes, evals, observabilidade**
- Lab: [labs/week2day1.ipynb](labs/week2day1.ipynb), ou [labs/week2day1free.ipynb](labs/week2day1free.ipynb) com modelos gratuitos

**Dia 2: RAG agêntico, MCP, memória**
- Lab: [labs/week2day2.ipynb](labs/week2day2.ipynb), ou [labs/week2day2free.ipynb](labs/week2day2free.ipynb) com modelos gratuitos

**Dia 3: Estado durável e humano no loop**
- Para começar da minha build: `git checkout week2day3-start`
- Lab: [labs/week2day3.ipynb](labs/week2day3.ipynb), ou [labs/week2day3free.ipynb](labs/week2day3free.ipynb) com modelos gratuitos
- Brief do produto: [labs/week2day3_product_DURABLE.md](labs/week2day3_product_DURABLE.md), copiado para `docs/DURABLE.md`
- Minha build: `git checkout week2day3-end`, depois `npm run seed` antes do primeiro `npm run dev`

**Dia 4: Enxames de agentes**
- Para começar da minha build: `git checkout week2day4-start`
- Lab: [labs/week2day4.ipynb](labs/week2day4.ipynb), ou [labs/week2day4free.ipynb](labs/week2day4free.ipynb) com modelos gratuitos
- Brief do produto: [labs/week2day4_product_SWARM.md](labs/week2day4_product_SWARM.md), copiado para `docs/SWARM.md`
- Minha build: `git checkout week2day4-end`

**Dia 5: Autoaperfeiçoamento, RSI**
- Para começar da minha build: `git checkout week2day5-start`
- Lab: [labs/week2day5.ipynb](labs/week2day5.ipynb), ou [labs/week2day5free.ipynb](labs/week2day5free.ipynb) com modelos gratuitos
- Brief do produto: [labs/week2day5_product_IMPROVE.md](labs/week2day5_product_IMPROVE.md), copiado para `docs/IMPROVE.md`
- Minha build: `git checkout week2day5-end`

### Semana 3: Torne-se um AI FDE

Nesta semana a UnderCover vai para produção na AWS, e a rota gratuita usa o Render. Para ver quanto você está gastando na AWS, execute `uv run monitor.py`.

**Dia 1: Arquiteto de soluções de IA**
- Lab: [labs/week3day1.ipynb](labs/week3day1.ipynb), configurando AWS, ou [labs/week3day1free.ipynb](labs/week3day1free.ipynb), configurando Render

**Dia 2: Segurança, guardrails, API gateways**
- Para começar da minha build: `git checkout week3day2-start`
- Lab 1: [labs/week3day2_lab1.ipynb](labs/week3day2_lab1.ipynb), ou [labs/week3day2_lab1free.ipynb](labs/week3day2_lab1free.ipynb) com modelos gratuitos
- Brief do produto: [labs/week3day2_product_SECURE.md](labs/week3day2_product_SECURE.md), copiado para `docs/SECURE.md`
- Minha build: `git checkout week3day2-end`, depois adicione `UNDERCOVER_API_KEY` ao seu `.env` com um valor aleatório de `uv run python -c "import secrets; print(secrets.token_hex(32))"`
- Lab 2: [labs/week3day2_lab2.ipynb](labs/week3day2_lab2.ipynb) na AWS, ou [labs/week3day2_lab2free.ipynb](labs/week3day2_lab2free.ipynb) no Render

**Dia 3: Camada de contexto enterprise e integrações**
- Para começar da minha build: `git checkout week3day3-start`
- Brief do produto: [labs/week3day3_product_CONTEXT.md](labs/week3day3_product_CONTEXT.md), copiado para `docs/CONTEXT.md`
- Minha build: `git checkout week3day3-end`
- Lab: [labs/week3day3.ipynb](labs/week3day3.ipynb) na AWS, ou [labs/week3day3free.ipynb](labs/week3day3free.ipynb) no seu computador

**Dia 4: Implantação em produção**
- Para começar da minha build: `git checkout week3day4-start`
- Lab 1: [labs/week3day4_lab1.ipynb](labs/week3day4_lab1.ipynb), AgentCore Runtime
- Brief do produto: [labs/week3day4_product_RUNTIME.md](labs/week3day4_product_RUNTIME.md), copiado para `docs/RUNTIME.md`
- Minha build: `git checkout week3day4-end`
- Lab 2: [labs/week3day4_lab2.ipynb](labs/week3day4_lab2.ipynb) na AWS, ou [labs/week3day4_lab2free.ipynb](labs/week3day4_lab2free.ipynb) no Render

**Dia 5: Capstone**
- Para começar da minha build: `git checkout week3day5-start`
- Brief do produto: [labs/week3day5_product_COPILOT.md](labs/week3day5_product_COPILOT.md), copiado para `docs/COPILOT.md`
- Minha build: `git checkout week3day5-end`
- Lab 1: [labs/week3day5_lab1.ipynb](labs/week3day5_lab1.ipynb) na AWS, ou [labs/week3day5_lab1free.ipynb](labs/week3day5_lab1free.ipynb) no Render
- Lab 2: [labs/week3day5_lab2.ipynb](labs/week3day5_lab2.ipynb), o teardown final

## As branches

| Comando | O que você obtém |
|---|---|
| `git checkout main` | O ponto de partida: setup, labs, guias, dados e os documentos e esqueleto do produto antes da build da Semana 1 Dia 3 |
| `git checkout week1day3-end` | O piloto: backend FastAPI, dashboard para analistas de sinistros e um primeiro agente |
| `git checkout week1day5-start` | Minha build até ali, com o brief em `docs/HARNESS.md` |
| `git checkout week1day5-end` | O harness do agente: ferramentas, middleware e instruções, e o manual de sinistros como documentos pesquisáveis |
| `git checkout week2day3-start` | Minha build até ali, com o brief em `docs/DURABLE.md` |
| `git checkout week2day3-end` | Estado durável: Supabase, agente de sinistro como grafo LangGraph que continua após reinício e regras de pagamento |
| `git checkout week2day4-start` | Minha build até ali, com o brief em `docs/SWARM.md` |
| `git checkout week2day4-end` | O enxame: um despachante, iniciado no dashboard, que processa sinistros com até 25 agentes em paralelo |
| `git checkout week2day5-start` | Minha build até ali, com o brief em `docs/IMPROVE.md` |
| `git checkout week2day5-end` | Autoaperfeiçoamento: configuração do agente versionada, agente melhorador cujas mudanças o analista aprova e login para analistas |
| `git checkout week3day2-start` | Minha build até ali, com o brief em `docs/SECURE.md` |
| `git checkout week3day2-end` | Segurança: chave de API do agente, verificação de instruções ocultas em sinistros e app pronto para Lambda |
| `git checkout week3day3-start` | Minha build até ali, com o brief em `docs/CONTEXT.md` |
| `git checkout week3day3-end` | Camada de contexto como servidor MCP próprio, memória do agente e ferramentas do agente via Gateway |
| `git checkout week3day4-start` | Minha build até ali, com o brief em `docs/RUNTIME.md` e as pastas `runtime/` e `agentcore/` para implantar o agente |
| `git checkout week3day4-end` | O agente como app AgentCore, e Aprovar ou Devolver para sinistro aguardando analista |
| `git checkout week3day5-start` | Minha build até ali, com o brief em `docs/COPILOT.md` |
| `git checkout week3day5-end` | Produto finalizado, com o UnderCover Copilot, um chat para analistas na barra lateral do dashboard |
