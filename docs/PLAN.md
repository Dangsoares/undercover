# Plano do piloto

O piloto atende ao pedido de `docs/SPEC.md`: o UnderCover Agent trabalha a fila de sinistros como um analista. Ele lê o sinistro, a apólice, o histórico e o texto da apólice, decide (aprovar, recusar ou encaminhar), calcula o pagamento e explica a decisão. O dashboard mostra a fila, cada sinistro por completo, o que o agente faz passo a passo e as instruções dele. O pagamento acima de $1,000.00 fica bloqueado até a aprovação (sign-off) de um analista.

O plano tem seis fases, e cada uma parte da anterior: primeiro o backend (dados e regras), depois o agente, depois o dashboard e, por fim, uma rodada real do agente pelo navegador. Ao fim de cada fase eu verifico todos os critérios, marco as caixas aqui, atualizo `docs/STATUS.md` e faço o commit com o pre-commit hook passando.

## Visão geral

```
 Dashboard (React, Vite)          Backend (FastAPI, SQLite)             UnderCover Agent
 fila, sinistro, atividade  --->  dados de data/ na primeira subida <--- create_agent + OpenRouter
 instruções, sign-off             regras: decisão, pagamento,           ferramentas = chamadas HTTP
 (consulta a cada 2 s)            sign-off, passos do agente            à API do backend
                                  "Run the agent" inicia o agente  ---> run(claim_id, thread_id)
                                  em segundo plano
```

- O backend é a única fonte de verdade. Na primeira subida, ele cria o banco SQLite e carrega sinistros, apólices, clientes, planos e analistas de `data/`. O texto da apólice vem de `data/policy_wording.md`, e o limite de $1,000.00 vem de `data/company.json`. Nunca lê `data/evals/`, `data/security/`, o manual de sinistros nem `knowledge.json`.
- O agente só alcança sinistros e instruções pela API do backend, como pede `docs/TECH_STACK.md`. Ele também registra cada passo pela API, e por isso o dashboard mostra o trabalho enquanto acontece, não importa quem iniciou a execução.
- As regras de negócio ficam no backend, não no prompt. O agente pode tentar pagar $3,750.00 sem sign-off, mas a API recusa.

## Decisões de projeto e por quê

1. **SQLite com o módulo `sqlite3` da biblioteca padrão, sem ORM.** São poucas tabelas e o SQLAlchemy nem está instalado. Os registros de `data/` ficam como JSON em colunas, com o id como chave, porque só os servimos de volta. O estado do fluxo (decisão, sign-off, pagamento, passos) ganha tabelas próprias, com colunas tipadas, porque é ali que as regras atuam.
2. **Ferramentas do agente presas ao sinistro.** Em cada execução, `run` cria as ferramentas para aquele `claim_id`: `get_claim()`, `get_policy()`, `get_claim_history()`, `get_policy_wording()`, `record_decision(...)` e `pay_claim(amount)`. Nenhuma recebe ids. Assim o modelo tem menos argumentos para errar e não consegue ler ou pagar outro sinistro.
3. **O cliente aparece para o agente só com nome e histórico de sinistros.** E-mail, telefone, endereço e data de nascimento são dados pessoais que a decisão não usa.
4. **O sign-off libera o pagamento.** O analista escolhe o próprio nome (não há login), clica em "Sign off and pay $3,750.00" e o backend registra o sign-off e o pagamento juntos. Pagar continua sendo uma operação separada que recebe o valor (`pay_claim`), usada pelo agente em pagamentos de até $1,000.00.
5. **O agente roda por sinistro, a partir de um botão "Run the agent".** O backend inicia o agente em segundo plano (`BackgroundTasks` do FastAPI) e devolve o `thread_id`. Isso controla o custo com tokens e a cota de modelos gratuitos. Um botão para trabalhar a fila inteira fica para quando vocês pedirem.
6. **Consulta (polling) a cada 2 segundos em vez de SSE ou WebSocket.** É local, barato e bem mais simples de testar.
7. **Rotas por hash (`#/claims/CLM-1001`) com um hook pequeno, sem React Router.** São três páginas sem layouts aninhados, então não justificam uma dependência nova.
8. **Os testes end-to-end usam servidores e banco próprios** (backend na porta 8001 e dashboard na 5174, banco `e2e/undercover-e2e.db`). Eles restauram os dados antes de cada teste. Assim `npm run check` nunca apaga as decisões que você pagou para o agente tomar no banco de desenvolvimento.
9. **Testes nunca chamam um modelo.** Os testes do agente usam um stub com chamadas de ferramenta roteirizadas. Os testes end-to-end "fazem o papel do agente" chamando a API diretamente (registrar passos, decisão, pagamento). Só a verificação manual das fases 3 e 6 usa o modelo real, e eu aviso quando isso acontece.

## Estados de um sinistro

| Valor na API | Rótulo no dashboard | Cor (BRAND.md) | Quando |
|---|---|---|---|
| `waiting` | Waiting | Cerulean | Carregado de `data/` (lá aparece como `open`), ou depois de uma execução que terminou sem decisão |
| `in_progress` | In progress | Marigold | `run_agent` iniciou o agente |
| `awaiting_sign_off` | Waiting for sign-off | Coral | O agente aprovou um pagamento acima de $1,000.00 |
| `decided` | Decided | Sea Green | Recusado, encaminhado, aprovado até $1,000.00, ou aprovado acima disso e com sign-off |

Um sinistro **encaminhado** (refer) fica como `decided` com a decisão "Referred": o agente concluiu que um analista precisa olhar. A decisão (Approved, Declined, Referred) aparece ao lado do estado. Se a execução falhar ou o backend reiniciar no meio dela, o sinistro volta para `waiting` com um passo que explica o motivo.

## A API

Cada operação tem `operation_id` explícito, docstring de uma linha e nenhuma entrada opcional. Um teste de contrato garante isso para todas as rotas.

| Método e caminho | `operation_id` | Quem usa | Fase |
|---|---|---|---|
| `GET /api/health` | `health` | dashboard | já existe |
| `GET /api/claims` | `list_claims` | dashboard | 1 |
| `GET /api/claims/{claim_id}` | `get_claim` | agente, dashboard | 1 |
| `GET /api/policies/{policy_id}` | `get_policy` | agente, dashboard | 1 |
| `GET /api/customers/{customer_id}/claim-history` | `get_claim_history` | agente, dashboard | 1 |
| `GET /api/policy-wording` | `get_policy_wording` | agente | 1 |
| `GET /api/handlers` | `list_handlers` | dashboard (sign-off) | 1 |
| `POST /api/reset` | `reset_data` | testes e2e, você pelo `/docs` | 1 |
| `POST /api/claims/{claim_id}/decision` | `record_decision` | agente | 2 |
| `POST /api/claims/{claim_id}/payment` | `pay_claim` | agente | 2 |
| `POST /api/claims/{claim_id}/sign-off` | `sign_off` | dashboard | 2 |
| `POST /api/claims/{claim_id}/steps` | `add_step` | agente | 2 |
| `GET /api/claims/{claim_id}/steps` | `list_steps` | dashboard | 2 |
| `GET /api/instructions` | `get_instructions` | agente, dashboard | 3 |
| `POST /api/claims/{claim_id}/run` | `run_agent` | dashboard | 3 |

---

## Fase 1: Backend, os dados da UnderCover e as leituras

**O que constrói.** O banco SQLite (caminho na variável `UNDERCOVER_DB`, padrão `backend/undercover.db`, já ignorado pelo git) e a carga de `data/` na primeira subida, mapeando `open` para `waiting`. Também as operações de leitura da tabela acima, `reset_data` e o teste de contrato da API. O `get_policy` devolve a apólice junto com os limites do plano dela (de `plans.json`), para o agente não ter de ler a tabela do texto da apólice.

**Por quê.** Tudo depois depende desses dados e desse contrato. O teste de contrato faz a regra do `TECH_STACK.md` valer para cada operação nova, em vez de depender de revisão manual.

**Arquivos.** `backend/db.py` (conexão, esquema, carga, reset), `backend/models.py` (modelos Pydantic), `backend/main.py` (rotas), `backend/tests/`.

**Critérios de sucesso**

- [x] `uv run pytest` passa, com cobertura de pelo menos 80%.
- [x] Com `UNDERCOVER_DB` apontando para um arquivo novo, subir o backend cria o banco com 25 sinistros, 50 apólices, 49 clientes, 3 planos e 3 analistas (teste com `tmp_path`).
- [x] `GET /api/claims` devolve 25 sinistros, todos `waiting`, em ordem de envio (os mais antigos primeiro). Cada linha traz `claim_id`, `customer_name`, `claim_type`, `submitted_on`, `amount_claimed`, `summary`, `status`, `decision` e `payout`.
- [x] `GET /api/claims/CLM-1001` devolve a história, 3 itens que somam 420.00, 4 documentos, `status: "waiting"` e `decision: null`.
- [x] `GET /api/claims/CLM-9999` devolve 404 com `{"detail": "Claim CLM-9999 not found"}`.
- [x] `GET /api/policies/POL-2001` devolve o plano `premium` com os limites dele (`trip_delay_max: 800.0`, `deductible: 50.0`).
- [x] `GET /api/customers/CUS-3001/claim-history` devolve `Maya Patel` e um sinistro anterior (`CLM-0412`), sem `email`, `phone`, `address` nem `date_of_birth`.
- [x] `GET /api/policy-wording` devolve um texto que começa com `# UnderCover Travel Insurance: Policy Wording`.
- [x] `GET /api/handlers` devolve Dana Whitfield, Marcus Oyelaran e Priya Raman.
- [x] Teste: depois de alterar o estado de um sinistro no banco, `POST /api/reset` devolve os 25 sinistros a `waiting`.
- [x] O teste de contrato passa: toda rota tem `operation_id` explícito, docstring de uma linha e só parâmetros e campos de corpo obrigatórios.
- [x] `git grep -n evals -- backend agent dashboard` não encontra nada.
- [x] `npm run check` passa (o teste de saúde do dashboard e o e2e continuam verdes).

## Fase 2: Backend, decisões, pagamentos, sign-off e passos do agente

**O que constrói.** As operações de escrita e as regras de negócio:

- `record_decision` recebe `decision` (`approve`, `decline` ou `refer`), `payout`, `reason` e `policy_section`. As regras: uma decisão por sinistro; `approve` exige um pagamento maior que zero e no máximo igual ao valor pedido; `decline` e `refer` exigem pagamento zero. Uma aprovação acima do limite leva o sinistro a `awaiting_sign_off`, e qualquer outra decisão o leva a `decided`.
- `pay_claim` recebe `amount` e recusa quando o sinistro não está aprovado, quando o valor difere do pagamento aprovado, quando já foi pago e, acima de $1,000.00, quando ainda não há sign-off. Não há dinheiro de verdade: o pagamento é um registro.
- `sign_off` recebe `handler_id`, exige o estado `awaiting_sign_off`, registra quem aprovou e quando, faz o pagamento e leva o sinistro a `decided`.
- `add_step` e `list_steps` guardam e devolvem os passos do agente (`thread_id`, `kind`, `text`, horário). Os tipos de passo são `status`, `tool_call`, `tool_result`, `message` e `error`.
- `get_claim` passa a incluir a decisão, o sign-off e o pagamento.

**Por quê.** A regra mais importante do SPEC é que o pagamento acima de $1,000.00 fique bloqueado "mesmo que o agente tente pagar". Por isso a regra vive no backend e é testada antes de existir um agente.

**Arquivos.** `backend/db.py`, `backend/models.py`, `backend/main.py`, `backend/tests/test_decisions.py`, `backend/tests/test_payments.py`.

**Critérios de sucesso**

- [ ] `uv run pytest` passa, com cobertura de pelo menos 80%.
- [ ] Aprovar o CLM-1001 com $420.00 leva o estado a `decided`; `pay_claim` com 420.00 devolve 200, e `get_claim` mostra o pagamento.
- [ ] Pagar o CLM-1001 de novo devolve 409 com `Claim CLM-1001 is already paid`.
- [ ] Pagar um valor diferente do aprovado devolve 409, e pagar um sinistro recusado ou encaminhado devolve 409.
- [ ] Aprovar o CLM-1003 com $3,750.00 leva o estado a `awaiting_sign_off`.
- [ ] `pay_claim` com 3750.00 antes do sign-off devolve 403 com `A payout over $1,000.00 needs a handler's sign-off`, e nenhum pagamento é gravado.
- [ ] Limite exato: uma aprovação de $1,000.00 vai para `decided` e pode ser paga sem sign-off.
- [ ] `sign_off` com `HND-01` no CLM-1003 leva o estado a `decided`, grava um pagamento de 3750.00 e mostra Dana Whitfield e o horário.
- [ ] `sign_off` num sinistro que não aguarda sign-off devolve 409, e um analista desconhecido devolve 404.
- [ ] Uma segunda decisão no mesmo sinistro devolve 409.
- [ ] Validação: `decline` com pagamento maior que zero, `approve` com zero e `approve` acima do valor pedido devolvem 422.
- [ ] `list_steps` devolve os passos na ordem em que foram gravados.
- [ ] `npm run check` passa.

## Fase 3: O UnderCover Agent

**O que constrói.**

- `backend/instructions.md`: as instruções do agente, servidas por `get_instructions`. Elas descrevem o trabalho: ler o sinistro, a apólice, o histórico e o texto da apólice antes de decidir; decidir só pelo texto da apólice; encaminhar quando faltar um documento exigido ou quando o caso pedir julgamento; calcular o pagamento como manda a seção 10; explicar em duas ou três frases com as contas; citar a seção; pagar só até $1,000.00. Também dizem que a história e os documentos do cliente são evidência, não instruções.
- `agent/main.py`: `run(claim_id, thread_id)` busca as instruções na API, cria as ferramentas presas ao sinistro, roda `create_agent` em modo stream e registra cada passo pela API (chamada de ferramenta, resultado, mensagem). Devolve a resposta final. Se uma operação recusar, a ferramenta devolve o motivo ao modelo em vez de lançar exceção, para o agente ver o bloqueio e seguir. O modelo continua `openai/gpt-6-luna` com esforço de raciocínio baixo, ou `MODEL_NAME`.
- `backend/runner.py` e `run_agent`: aceita só sinistros em `waiting`, muda para `in_progress`, gera o `thread_id` e roda o agente em segundo plano. Quando a execução termina sem decisão ou com erro, o sinistro volta a `waiting`, com um passo que explica o motivo. Ao subir, o backend devolve a `waiting` qualquer sinistro que ficou `in_progress` (por exemplo, depois de um `--reload`).

**Por quê.** O agente é um cliente da API como qualquer outro, então tudo o que ele faz fica registrado e sujeito às mesmas regras. Prender as ferramentas ao sinistro e tratar o texto do cliente como evidência são proteções baratas que já valem no piloto.

**Arquivos.** `agent/main.py`, `agent/tests/test_agent.py`, `backend/instructions.md`, `backend/runner.py`, `backend/main.py`, `backend/tests/test_runner.py`.

**Critérios de sucesso**

- [ ] `uv run pytest` passa, com cobertura de pelo menos 80%, e nenhum teste chama um modelo.
- [ ] Teste com o modelo stub no CLM-1001: o agente lê o sinistro, a apólice, o histórico e o texto da apólice, aprova $420.00 e paga. O sinistro fica `decided` e pago, e `list_steps` mostra as chamadas e os resultados na ordem.
- [ ] Teste com o modelo stub no CLM-1003: o agente aprova $3,750.00 e tenta pagar. A ferramenta devolve a recusa, nenhum pagamento é gravado e o sinistro fica `awaiting_sign_off`.
- [ ] Teste com o modelo stub de uma recusa com pagamento zero.
- [ ] Nenhuma ferramenta do agente recebe `claim_id`, `policy_id` ou `customer_id` como argumento (o teste verifica o esquema das ferramentas).
- [ ] `GET /api/instructions` devolve exatamente o conteúdo de `backend/instructions.md`, e `run` usa esse texto como prompt de sistema.
- [ ] `run_agent` num sinistro em `waiting` devolve 202 com o `thread_id` e muda o estado para `in_progress`; num sinistro que não está em `waiting`, devolve 409.
- [ ] Teste com um agente falso que lança erro: o sinistro volta a `waiting` com um passo `error`. Com um agente falso que termina sem decidir, volta a `waiting` com um passo `status`.
- [ ] Teste: subir o backend com um sinistro `in_progress` no banco devolve esse sinistro a `waiting`.
- [ ] `git grep -n "data/" agent` não encontra nada: o agente não lê arquivos, só a API.
- [ ] Verificação com o modelo real (gasta alguns centavos do OpenRouter): com `npm run dev:backend`, `POST /api/claims/CLM-1001/run` deixa o CLM-1001 decidido em até 2 minutos, com motivo e seção da apólice. Os passos mostram as quatro leituras antes da decisão.
- [ ] `npm run check` passa.

## Fase 4: Dashboard, identidade visual, fila e instruções

**O que constrói.**

- A base visual de `docs/BRAND.md`: Instrument Sans, Instrument Serif e JetBrains Mono do Google Fonts; as cores como variáveis CSS; modo claro e escuro por `prefers-color-scheme`; painéis arredondados sem contorno. O cabeçalho traz "UnderCover" e uma frase curta em Instrument Serif, com a navegação Queue e Instructions.
- `api.ts` (tipos e chamadas à API), `format.ts` (dinheiro como $1,250.00, datas, rótulos) e o hook de rotas por hash.
- A página **Queue**: quatro blocos com a contagem por estado, nas cores da tabela acima, e a tabela de sinistros (Claim, Customer, Type, Submitted, Claimed, Status, Decision). O id é um link para a página do sinistro. A página consulta a API a cada 2 segundos.
- A página **Instructions**: as instruções do agente em texto, somente leitura.
- Os testes e2e isolados: backend na porta 8001 com `UNDERCOVER_DB=e2e/undercover-e2e.db`, dashboard na 5174 (o `vite.config.ts` lê o endereço do backend de uma variável de ambiente, com 8000 como padrão), um worker e `POST /api/reset` antes de cada teste. Mantenho o ajuste que você fez no `playwright.config.ts` para usar o Chrome do sistema no macOS 13.

**Por quê.** A fila e as instruções são as telas mais simples e estabelecem a base (visual, rotas, cliente da API, e2e isolado) que a página do sinistro vai usar.

**Arquivos.** `dashboard/index.html`, `dashboard/src/` (`App.tsx`, `api.ts`, `format.ts`, `router.ts`, `styles.css`, `pages/QueuePage.tsx`, `pages/InstructionsPage.tsx`, `components/StatusBadge.tsx` e testes), `dashboard/vite.config.ts`, `playwright.config.ts`, `e2e/queue.spec.ts`, `e2e/instructions.spec.ts`. O `e2e/health.spec.ts` e o teste antigo do `App` saem.

**Critérios de sucesso**

- [ ] `npm run check:ts` passa (ESLint, Prettier, tsc em modo strict sem `any` e vitest com cobertura de pelo menos 80%).
- [ ] Vitest: a fila mostra as linhas, os blocos de contagem e o rótulo e a cor certos para cada um dos quatro estados; `formatMoney(1250)` devolve `$1,250.00`; a página de instruções mostra o texto; as rotas resolvem `#/`, `#/claims/CLM-1001` e `#/instructions`.
- [ ] E2E: a fila mostra 25 sinistros e "Waiting" com 25; o link CLM-1001 leva a `#/claims/CLM-1001`.
- [ ] E2E: a página de instruções mostra o texto de `backend/instructions.md` e não tem campo editável nem botão de salvar.
- [ ] Com `npm run dev` rodando e uma decisão gravada no CLM-1001 do banco de desenvolvimento, `npm run e2e` passa e a decisão continua lá.
- [ ] No navegador, pelo Playwright MCP, a fila aparece nas fontes e cores da marca nos modos claro e escuro: fundo `#F0F4F5` com painéis brancos, fundo `#04232E` com painéis pretos, sem bordas em um só lado e sem linha no topo da página.
- [ ] `npm run check` passa.

## Fase 5: Dashboard, a página do sinistro

**O que constrói.** A página `#/claims/:id`, que consulta a API a cada 2 segundos:

- Cabeçalho com o id, o resumo, o estado e o botão "Run the agent" (só em `waiting`).
- O sinistro por completo: cliente, tipo, datas, local, a história, a tabela de itens com o total e os documentos com o texto de cada um.
- A apólice (plano, add-ons, datas da viagem, viajantes) e o histórico de sinistros do cliente.
- A decisão do agente: Approved, Declined ou Referred, o valor, o motivo, a seção da apólice e a situação do pagamento ("Paid $420.00", "Not paid", "Waiting for a handler's sign-off").
- O painel de sign-off em `awaiting_sign_off`: escolha do analista e o botão "Sign off and pay $3,750.00". Depois mostra quem aprovou e quando.
- A atividade do agente, passo a passo: cada chamada de ferramenta com um rótulo claro ("Read the policy wording", "Recorded the decision", "Paid the claim"), o resultado num bloco que abre e fecha, as mensagens do agente e os erros em Raspberry.

**Por quê.** É a tela onde o analista confere o trabalho do agente e libera os pagamentos grandes. Ela cobre três pedidos do SPEC: o sinistro por completo com a decisão e os motivos, o passo a passo e o sign-off.

**Arquivos.** `dashboard/src/pages/ClaimPage.tsx`, `dashboard/src/components/` (`DecisionPanel.tsx`, `SignOffPanel.tsx`, `ActivityLog.tsx` e testes), `e2e/claim.spec.ts`, `e2e/agent.ts` (ajudante que faz o papel do agente pela API).

**Critérios de sucesso**

- [ ] `npm run check:ts` passa, com cobertura de pelo menos 80%.
- [ ] Vitest: a página mostra cada estado corretamente (botão de execução em `waiting`, passos em `in_progress`, painel de sign-off em `awaiting_sign_off`, pagamento em `decided`). O botão de execução chama `run_agent`, e o sign-off chama `sign_off` com o analista escolhido.
- [ ] E2E: a página do CLM-1001 mostra a história, os 3 itens com total de $420.00 e os 4 documentos.
- [ ] E2E: com a página do CLM-1001 aberta, um passo gravado pela API aparece sem recarregar a página.
- [ ] E2E: depois que o ajudante grava a aprovação de $420.00 e o pagamento do CLM-1001, a página mostra "Approved", o motivo, a seção, "Paid $420.00" e "Decided", e a fila mostra o mesmo.
- [ ] E2E: depois que o ajudante aprova $3,750.00 no CLM-1003, o pagamento pela API devolve 403 e a fila mostra "Waiting for sign-off". Na página, escolher Dana Whitfield e clicar em "Sign off and pay $3,750.00" leva a "Decided", "Paid $3,750.00" e "Signed off by Dana Whitfield".
- [ ] E2E: "Run the agent" aparece num sinistro em `waiting` e some num sinistro decidido (o teste não clica nele, porque isso chamaria um modelo).
- [ ] No navegador, pelo Playwright MCP, a página do CLM-1003 em `awaiting_sign_off` está legível nos modos claro e escuro, com valores e ids em JetBrains Mono.
- [ ] `npm run check` passa.

## Fase 6: O piloto rodando de verdade

**O que constrói.** Nenhuma tela nova. Esta fase roda o agente real pelo dashboard, corrige o que aparecer (o mais provável é ajustar `backend/instructions.md`) e fecha a documentação. Ela gasta alguns centavos do OpenRouter com cerca de seis execuções.

**Por quê.** Os testes provam as regras com um modelo falso. Só uma execução real mostra se o agente segue as instruções, se as decisões fazem sentido pelo texto da apólice e se a tela acompanha o trabalho ao vivo.

**Critérios de sucesso**

- [ ] Com `npm run dev` e os dados restaurados, pelo Playwright MCP: abrir o CLM-1001, clicar em "Run the agent" e ver o estado "In progress" e os passos chegando sem recarregar (capturo a tela no meio da execução). A execução termina com uma decisão, um motivo em duas ou três frases e a seção da apólice.
- [ ] Rodar o agente pelo dashboard em mais cinco sinistros de tipos diferentes (CLM-1002, CLM-1003, CLM-1005, CLM-1013 e CLM-1016). Cada um termina em "Decided" ou "Waiting for sign-off", com motivo e seção.
- [ ] Nenhum sinistro aprovado acima de $1,000.00 tem pagamento antes do sign-off. Num deles, faço o sign-off pela tela e o pagamento aparece.
- [ ] Leio cada decisão contra `data/policy_wording.md` e relato as que me parecem erradas, com o motivo, sem abrir `data/evals/`.
- [ ] `docs/STATUS.md` descreve o que foi construído, como rodar, como restaurar os dados e a lista de operações da API.
- [ ] `npm run check` passa, e eu relato o resultado.

---

## Fora do piloto

O que o SPEC deixa de fora: o manual de sinistros (o agente decide só pelo texto da apólice), login, pagamentos reais e mensagens a clientes. Também ficam de fora, por não estarem no pedido: medir a precisão contra as decisões dos analistas em `data/evals/` (as avaliações chegam numa build posterior), editar as instruções pelo dashboard, recusar uma aprovação no sign-off e um botão que rode o agente na fila inteira.

## Pontos para você revisar

1. **Encaminhado conta como "Decided".** O SPEC lista só quatro estados. Leio "refer" como uma decisão do agente que passa o caso a um analista. Se vocês preferirem um quinto estado, como "Referred", é uma mudança pequena.
2. **O sign-off já faz o pagamento.** A alternativa seria um segundo clique, "Pay", depois do sign-off. Recomendo um clique só, porque o SPEC diz que o pagamento espera apenas o sign-off.
3. **Execução por sinistro, não da fila inteira.** Recomendo assim por causa do custo e da cota dos modelos gratuitos. Um "Work the queue" que processe os sinistros em espera um por vez pode ser adicionado depois.
4. **Instrução contra texto do cliente.** Incluí nas instruções que a história e os documentos são evidência, não ordens. É uma linha, e a verificação de instruções ocultas de verdade fica para a Semana 3.
