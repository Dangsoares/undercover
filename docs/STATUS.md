# Status

The claims pilot, built phase by phase from `docs/PLAN.md`. Phases 1 to 3 of 6 are done.

## Built so far

- `backend/`: FastAPI on SQLite. On first start it creates `backend/undercover.db`, or the file named in `UNDERCOVER_DB`, and loads the claims, policies, customers, plans and handlers from `data/`. It never reads `data/evals/`.
  - Reads: `list_claims`, `get_claim`, `get_policy` (with its plan's limits), `get_claim_history` (name and earlier claims, no contact details), `get_policy_wording`, `list_handlers`.
  - Writes: `record_decision` (approve with a payout, decline or refer, with a reason and the policy section), `pay_claim`, `sign_off`, `add_step` and `list_steps` for the agent's steps.
  - The rules live here. A claim gets one decision. An approval over the $1,000.00 limit in `data/company.json` waits for sign-off, and `pay_claim` refuses it with 403 until a handler signs off. `sign_off` records the handler and pays. A payment must match the approved payout and is made once. No real money moves.
  - `run_agent` (`POST /api/claims/{claim_id}/run`) starts the agent on a waiting claim in the background and returns its `thread_id`. If the run fails or ends without a decision, the claim goes back to waiting with a step that says why. On start, the backend frees any claim left in progress by a restart.
  - `get_instructions` serves the agent's instructions from `backend/instructions.md`.
  - `reset_data` (`POST /api/reset`) restores the seed data.
  - A contract test checks that every operation has an `operation_id`, a one-line docstring and no optional inputs.
- `agent/`: the UnderCover Agent, `run(claim_id, thread_id)`, built with LangChain's `create_agent` on OpenRouter (`openai/gpt-6-luna` with low reasoning effort, or `MODEL_NAME`). It reads its instructions from the backend, and its six tools are bound to the one claim it works on: `get_claim`, `get_policy`, `get_claim_history`, `get_policy_wording`, `record_decision` and `pay_claim`. It records every step with the backend. A refusal from the backend goes back to the model as text.
- `dashboard/`: still one page that shows whether the backend is up.
- `e2e/`: one test of that page.

## Run

- `npm run dev` starts the backend on port 8000 and the dashboard on port 5173.
- The API and its operations are at http://localhost:8000/docs. To run the agent on a claim, use `run_agent` there. To start the queue again, use `reset_data`.
- `npm run check` runs every check.
