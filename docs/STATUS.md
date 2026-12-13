# Status

The claims pilot from `docs/SPEC.md` is built, in the six phases of `docs/PLAN.md`.

## Built

- `backend/`: FastAPI on SQLite. On first start it creates `backend/undercover.db`, or the file named in `UNDERCOVER_DB`, and loads the claims, policies, customers, plans and handlers from `data/`. It never reads `data/evals/`, `data/security/` or the claims manual.
  - The rules live here. A claim gets one decision. An approval over the $1,000.00 limit in `data/company.json` waits for a handler's sign-off, and `pay_claim` refuses it with 403 until then, whoever asks. `sign_off` records the handler and pays. A payment must match the approved payout and is made once. No real money moves.
  - `run_agent` starts the agent on a waiting claim in the background. Every run ends with a status step: "The agent finished.", or, if the run failed or ended without a decision, a step that says the claim is back in the queue. On start, the backend frees any claim that a restart left in progress.
  - A contract test checks that every operation has an `operation_id`, a one-line docstring and no optional inputs.
- `agent/`: the UnderCover Agent, `run(claim_id, thread_id)`, with a command line in `agent/__main__.py`, built with LangChain's `create_agent` on OpenRouter (`openai/gpt-6-luna` with low reasoning effort, or `MODEL_NAME`). It reads its instructions from the backend (`backend/instructions.md`). Its six tools are bound to the one claim it works on: `get_claim`, `get_policy`, `get_claim_history`, `get_policy_wording`, `record_decision` and `pay_claim`. It records every step with the backend, and a refusal from the backend goes back to the model as text.
- `dashboard/`: React, Vite and TypeScript in the look of `docs/BRAND.md`, with light and dark mode. Pages use hash routes and refresh every 2 seconds.
  - Queue (`#/`): a count for each status and every claim with its customer, type, date, amount, status and decision.
  - Claim (`#/claims/CLM-1001`): the claim in full, the policy, the customer's claim history, the agent's decision with its reason, policy section and payment, and the agent's activity step by step as it works. A waiting claim has a "Run the agent" button. A claim waiting for sign-off has a panel where a handler picks their name and signs off, which pays the claim.
  - Instructions (`#/instructions`): the agent's instructions, read only.
- `e2e/`: Playwright tests of the queue, the claim page, the sign-off and the instructions. They start their own backend on port 8001, with the database `e2e/undercover-e2e.db`, and their own dashboard on port 5174. Each test restores the seed data first, so `npm run e2e` never touches the data that `npm run dev` uses. `e2e/agent.ts` plays the agent's part through the API, so no test calls a model.

## Run

- `npm run dev` starts the backend on port 8000 and the dashboard at http://localhost:5173.
- Run the agent from the command line, with the backend running:
  - `uv run -m agent` works every waiting claim, one at a time in queue order.
  - `uv run -m agent CLM-1001` works one claim.
  - Both start each claim through `run_agent`, the same path as the dashboard, and print its steps as they arrive.
- Or open a claim in the dashboard and press "Run the agent".
- Each run calls the model in `MODEL_NAME`, or GPT-6 Luna, with `OPENROUTER_API_KEY` from `.env`. The agent runs inside the backend, so restart the backend after changing `MODEL_NAME`.
- To start the queue again, run `reset_data` at http://localhost:8000/docs, or delete `backend/undercover.db` and restart.
- `npm run check` runs every check.

## API

| Operation | Method and path |
|---|---|
| `health` | `GET /api/health` |
| `list_claims` | `GET /api/claims` |
| `get_claim` | `GET /api/claims/{claim_id}` |
| `get_policy` | `GET /api/policies/{policy_id}` |
| `get_claim_history` | `GET /api/customers/{customer_id}/claim-history` |
| `get_policy_wording` | `GET /api/policy-wording` |
| `list_handlers` | `GET /api/handlers` |
| `get_instructions` | `GET /api/instructions` |
| `record_decision` | `POST /api/claims/{claim_id}/decision` |
| `pay_claim` | `POST /api/claims/{claim_id}/payment` |
| `sign_off` | `POST /api/claims/{claim_id}/sign-off` |
| `add_step` | `POST /api/claims/{claim_id}/steps` |
| `list_steps` | `GET /api/claims/{claim_id}/steps` |
| `run_agent` | `POST /api/claims/{claim_id}/run` |
| `reset_data` | `POST /api/reset` |

## The first real run

Six claims were run with GPT-6 Luna from the dashboard. They were read against the policy wording, not against `data/evals/`.

| Claim | Decision | Notes |
|---|---|---|
| CLM-1001 | Approved, $420.00, paid | Trip delay over the 6-hour wait. The reason calls the 11:40 departure "p.m."; the outcome stands either way. |
| CLM-1002 | Approved, $580.00, paid | Suit capped at the $300 per-item limit, less the carrier's $400 and the $50 deductible. |
| CLM-1003 | Approved, $3,750.00 | Waited for sign-off with no payment, then paid after a handler signed off. |
| CLM-1005 | Approved, $243.00, paid | A giraffe ate the passport. Covered by the wording; the claims manual, left out of the pilot, has rules on wild animals. |
| CLM-1013 | Declined | A 7 hour 5 minute delay, short of the 12-hour Economy wait. |
| CLM-1016 | Declined | Pre-existing: a urologist visit and a change in medication 37 days before the policy was bought. |
