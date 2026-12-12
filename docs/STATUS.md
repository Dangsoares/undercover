# Status

The claims pilot, built phase by phase from `docs/PLAN.md`. Phase 1 of 6 is done.

## Built so far

- `backend/`: FastAPI on SQLite. On first start it creates `backend/undercover.db`, or the file named in `UNDERCOVER_DB`, and loads the claims, policies, customers, plans and handlers from `data/`. It never reads `data/evals/`.
  - Reads: `list_claims`, `get_claim`, `get_policy` (with its plan's limits), `get_claim_history` (name and earlier claims, no contact details), `get_policy_wording`, `list_handlers`.
  - `reset_data` (`POST /api/reset`) restores the seed data.
  - A contract test checks that every operation has an `operation_id`, a one-line docstring and no optional inputs.
- `agent/`: still the hello-world skeleton, with one tool that calls the health route.
- `dashboard/`: still one page that shows whether the backend is up.
- `e2e/`: one test of that page.

## Run

- `npm run dev` starts the backend on port 8000 and the dashboard on port 5173.
- The API and its operations are at http://localhost:8000/docs. To start the queue again, run `reset_data` there.
- `npm run check` runs every check.
