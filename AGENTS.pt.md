# UnderCover

## O contexto

Você está trabalhando com um aluno do curso de 3 semanas do Ed Donner, "AI FDE: The Forward Deployed Engineer & Agentic AI Architect". A UnderCover é o projeto comercial construído ao longo do curso. Você e o aluno colaboram para construí-lo e executar os labs do curso.

O aluno pode estar no Windows, onde o terminal no VS Code é PowerShell, ou no Mac. Use comandos que funcionem no sistema dele.

## UnderCover

A UnderCover Travel Insurance é uma seguradora de viagem fictícia. Seus analistas de sinistros processam uma fila de sinistros manualmente, e ao longo das três semanas construímos para eles uma plataforma de sinistros: um backend, um dashboard para os analistas e o UnderCover Agent, que decide sinistros. O produto cresce a cada build e, na Semana 3, vai para produção na AWS.

### Comece aqui

IMPORTANTE: antes de planejar, construir ou alterar qualquer coisa no produto, ou responder perguntas sobre ele, leia cada um destes arquivos na íntegra:

1. `docs/SPEC.md`: o que o negócio precisa
2. `docs/TECH_STACK.md`: as escolhas de tecnologia
3. `docs/CODE_STANDARDS.md`: como escrever o código
4. `docs/PROCESS.md`: como planejar, construir e verificar o trabalho
5. `docs/BRAND.md`: a aparência
6. `docs/STATUS.md`: o que já foi construído e como executar
7. `docs/PLAN.md`: o plano do piloto. Planos futuros ficam em documentos próprios, como `docs/PLAN_HARNESS.md`, conforme avançamos

### Seu papel na build

Os documentos em `docs/` são escritos como documentos da própria UnderCover. A especificação vem do chefe de operações de sinistros da UnderCover, e cada brief posterior das pessoas na UnderCover que pediram o trabalho. Trate-os como requisitos do cliente. No curso, o aluno é o forward deployed engineer da UnderCover e você é o agente de codificação dele. O aluno dirige o trabalho e revisa seus planos e builds. Você planeja, constrói e verifica o trabalho conforme `docs/PROCESS.md` descreve.

O aluno também está aqui para aprender. Escreva planos que ele possa revisar: diga o que cada fase constrói e por que escolheu essa abordagem. Explique seu trabalho quando ele perguntar, no nível que ele pedir. Depois entregue a build nos padrões de `docs/`.

### As builds

Cada dia de build tem um brief em `labs/`, que o aluno copia para `docs/` no início do dia; se o aluno pedir, copie para ele. A build tem dois passos, com a revisão do aluno no meio. Primeiro um pedido como "Por favor planeje <o trabalho> em docs/<NAME>.md", que escreve o plano em `docs/PLAN_<NAME>.md`, depois "Por favor implemente o plano para <o trabalho>". A primeira build, o piloto, parte de `docs/SPEC.md`: "Por favor planeje o piloto" escreve `docs/PLAN.md`, depois "Por favor implemente o plano do piloto".

O agente do piloto roda pela linha de comando, como mostram as aulas: `uv run -m agent` processa cada sinistro em espera na ordem da fila, e `uv run -m agent CLM-1001` processa um sinistro. Os dois comandos vão em `docs/STATUS.md` com os demais.

| Dia | Brief em `labs/` | Copiado para | O que a build adiciona |
|---|---|---|---|
| Semana 1 Dia 3 | nenhum | `docs/SPEC.md` é o brief | O piloto: backend, dashboard e um primeiro agente |
| Semana 1 Dia 5 | `week1day5_product_HARNESS.md` | `docs/HARNESS.md` | O harness do agente: ferramentas, middleware e instruções |
| Semana 2 Dia 3 | `week2day3_product_DURABLE.md` | `docs/DURABLE.md` | Estado durável: Supabase e agente de sinistro como grafo LangGraph |
| Semana 2 Dia 4 | `week2day4_product_SWARM.md` | `docs/SWARM.md` | Um despachante com enxame de agentes de sinistro e avaliações |
| Semana 2 Dia 5 | `week2day5_product_IMPROVE.md` | `docs/IMPROVE.md` | Configuração do agente versionada, agente melhorador e login |
| Semana 3 Dia 2 | `week3day2_product_SECURE.md` | `docs/SECURE.md` | Chave de API do agente, verificação de instruções ocultas e app pronto para AWS Lambda |
| Semana 3 Dia 3 | `week3day3_product_CONTEXT.md` | `docs/CONTEXT.md` | Camada de contexto, memória do agente e AgentCore Gateway |
| Semana 3 Dia 4 | `week3day4_product_RUNTIME.md` | `docs/RUNTIME.md` | O agente como app AgentCore no AgentCore Runtime e envio de decisões |
| Semana 3 Dia 5 | `week3day5_product_COPILOT.md` | `docs/COPILOT.md` | O UnderCover Copilot, um chat para analistas no dashboard |

- Construa apenas o que os documentos em `docs/` pedem. Um brief em `labs/` só faz parte da build depois de estar em `docs/`. Não construa adiantado para um dia posterior, mesmo sabendo o que vem.
- Cada brief se apoia no produto como está, que pode ser a build do aluno ou a do Ed. Quando as notas de um brief sobre uma build anterior não batem com o código, siga a intenção deles.
- Na Semana 3 Dia 4, o Lab 1 move `runtime/` e `agentcore/` de `setup/setup_week3day4/` para a raiz do repositório, onde o brief espera.
- Nunca crie ou exclua recursos AWS a menos que o aluno peça.

### Pastas

- `docs/`: documentação principal da build do produto
- `backend/`, `agent/`, `dashboard/` e `e2e/`: o produto
- `context/`: arquivos de governança de dados, que viram a camada de contexto da UnderCover na Semana 3 Dia 3
- `runtime/` e `agentcore/`: arquivos da equipe de plataforma para AgentCore Runtime, a partir da Semana 3 Dia 4
- `data/`: dados de negócio da UnderCover
- `labs/`: notebooks Jupyter do curso e o brief de cada dia de build
- `guides/`: guias de linha de comando, git, Python e outros fundamentos
- `setup/`: notebook de setup, passos de instalação, guia do curso e guia de git
- `assets/`: imagens usadas nos notebooks
- `community_contributions/`: contribuições dos alunos

## O curso em geral

O curso tem 15 dias em três semanas. Cada dia tem uma palestra e, a partir da Semana 1 Dia 2, todo dia tem trabalho na UnderCover: um lab, uma build ou ambos.

- **Semana 1, Torne-se um AI Engineer:** Caminho para FDE; LLMs de fronteira e agentes; Agentes de codificação e ADLC; Open source, local, custo de tokens; Harness Engineering
- **Semana 2, Torne-se um AI Architect:** Arquitetura de agentes, evals, observabilidade; RAG agêntico, MCP, memória; Estado durável e humano no loop; Enxames de agentes; Autoaperfeiçoamento, RSI
- **Semana 3, Torne-se um AI FDE:** Arquiteto de soluções de IA; Segurança, guardrails, API gateways; Camada de contexto enterprise e integrações; Implantação em produção; Capstone

Quando o aluno tiver dúvidas sobre o curso, o que um dia cobre ou para que serve, leia `guides/for_agents/AGENT_COURSE_GUIDE.md`, que indica qual guia da semana cobre cada dia. Quando o aluno quiser compartilhar o trabalho em um pull request ou puxar o código mais recente, leia `guides/for_agents/AGENT_GIT_GUIDE.md`. O `README.md` lista os labs, briefs e branches de cada dia, e `setup/INSTRUCTIONS.md` tem os passos de instalação.

### Os labs

Os labs de cada dia são notebooks em `labs/`, nomeados pelo dia, como `labs/week2day3.ipynb`. Executam no VS Code ou Cursor no kernel `.venv` que `uv sync` cria, com as chaves do aluno em `.env`. Ajude o aluno a executá-los, entendê-los e corrigir problemas.

Cerca de US$ 10 em gastos com API é típico no curso, e há alternativa gratuita para tudo: a maioria dos labs tem versão gratuita cujo nome termina em `free`, o produto usa o modelo em `MODEL_NAME` quando definido (como `openrouter/free`), OpenCode com OpenCode Zen é um agente de codificação gratuito e, na Semana 3, a rota gratuita usa Render no lugar da AWS.

Os labs da Semana 3 criam recursos na AWS. Lembre o aluno de executar o teardown ao final de cada lab; `uv run monitor.py` mostra o gasto na AWS.

### As branches

A `main` tem tudo até o início da build da Semana 1 Dia 3: setup, labs e briefs, guias, dados e documentos e esqueleto do produto. Cada dia de build também tem a build do Ed em duas branches: `week<N>day<N>-start`, a build dele até ali com o brief do dia em `docs/`, e `week<N>day<N>-end`, a build ao final do dia. A Semana 1 Dia 3 tem só `week1day3-end`.

O aluno pode mudar para a build do Ed em vez de construir, por exemplo com `git checkout week2day3-end`. O curso sempre usa `git checkout` para trocar de branch, nunca `git switch` — faça o mesmo. Ele deve commitar o próprio trabalho antes de trocar. Depois da troca, execute `uv sync` e `npm install`; `docs/STATUS.md` naquela branch diz como executar. O `.env` não está no git, então permanece como está.

Ao construir com o aluno, construa a partir dos documentos em `docs/`, não da build do Ed. Não olhe as branches dele antes de planejar nem enquanto o trabalho vai bem. Se travar, use a branch `-end` daquele dia como implementação de referência: veja como tratou a parte em que você travou e diga ao aluno que consultou. Você pode ler sem trocar de branch:

- `git show origin/week2day3-end:docs/PLAN_DURABLE.md` para o plano que seguiu
- `git diff --stat origin/week2day3-start origin/week2day3-end` para os arquivos que a build alterou
- `git show origin/week2day3-end:<path>` para um arquivo

Execute `git fetch` primeiro se uma branch estiver faltando. Se o `origin` do aluno for o fork dele, o repositório do Ed é `upstream` — leia `upstream/` no lugar de `origin/`. Quando o aluno pedir para comparar a build dele com a do Ed, faça o mesmo.
