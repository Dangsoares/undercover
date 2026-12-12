import {
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { expect, it } from "vitest";
import type { Claim, Step } from "../api";
import { HANDLERS, HISTORY, POLICY, claim, mockApi, step } from "../testing";
import { ClaimPage } from "./ClaimPage";

const APPROVED = {
  decision: "approve" as const,
  payout: 3750,
  reason: "The fall is covered. $3,800.00 less the $50.00 deductible.",
  policy_section: "Section 7, Emergency Medical",
  decided_at: "2026-12-12T22:12:00+00:00",
};

function show(current: Claim, steps: Step[] = [], extra = {}) {
  const fetchMock = mockApi({
    [`/api/claims/${current.claim_id}`]: current,
    [`/api/claims/${current.claim_id}/steps`]: steps,
    "/api/policies/POL-2001": POLICY,
    "/api/customers/CUS-3001/claim-history": {
      ...HISTORY,
      previous_claims: [],
    },
    "/api/handlers": HANDLERS,
    ...extra,
  });
  render(<ClaimPage claimId={current.claim_id} />);
  return fetchMock;
}

it("shows a waiting claim in full, with the policy and history", async () => {
  mockApi({
    "/api/claims/CLM-1001": claim(),
    "/api/claims/CLM-1001/steps": [],
    "/api/policies/POL-2001": POLICY,
    "/api/customers/CUS-3001/claim-history": HISTORY,
  });
  render(<ClaimPage claimId="CLM-1001" />);

  expect(
    await screen.findByText("My flight home from Rome was canceled."),
  ).toBeDefined();
  expect(screen.getByText("Waiting")).toBeDefined();
  expect(screen.getByText("Airport hotel")).toBeDefined();
  expect(screen.getByText("$420.00")).toBeDefined();
  expect(screen.getByText("Hotel receipt")).toBeDefined();
  expect(screen.getByText("Hotel Aurelia. Total paid: $245.00.")).toBeDefined();
  expect(
    screen.getByText("The agent has not decided this claim yet."),
  ).toBeDefined();
  expect(
    screen.getByText("The agent has not worked on this claim yet."),
  ).toBeDefined();
  expect(await screen.findByText("UnderCover Premium")).toBeDefined();
  expect(screen.getByText("Electronics plus")).toBeDefined();
  expect(
    await screen.findByText("Checked bag arrived 30 hours late in Lisbon"),
  ).toBeDefined();
});

it("starts the agent on a waiting claim", async () => {
  const fetchMock = show(claim(), [], {
    "POST /api/claims/CLM-1001/run": { claim_id: "CLM-1001", thread_id: "t" },
  });
  fireEvent.click(await screen.findByRole("button", { name: "Run the agent" }));
  await waitFor(() => {
    expect(
      fetchMock.mock.calls.some(
        ([path, init]) =>
          path === "/api/claims/CLM-1001/run" && init?.method === "POST",
      ),
    ).toBe(true);
  });
});

it("says why the agent could not start", async () => {
  show(claim());
  fireEvent.click(await screen.findByRole("button", { name: "Run the agent" }));
  expect((await screen.findByRole("alert")).textContent).toBe("Not found");
});

it("shows the agent's steps while it works", async () => {
  show(claim({ status: "in_progress" }), [
    step(1, "status", "The agent started work."),
    step(2, "tool_call", "get_policy_wording"),
    step(3, "tool_result", "get_policy_wording\n# Policy Wording"),
    step(4, "tool_call", 'pay_claim\n{"amount": 3750}'),
    step(5, "tool_result", "pay_claim\nRefused (403): A payout needs sign-off"),
    step(6, "message", "Approved; the payment waits for sign-off."),
    step(7, "error", "The agent failed: timeout"),
    step(8, "tool_call", "unknown_tool"),
  ]);
  const log = await screen.findByRole("region", { name: "Agent activity" });
  expect(await within(log).findByText("The agent started work.")).toBeDefined();
  expect(within(log).getByText("Read the policy wording")).toBeDefined();
  expect(
    within(log).getByText("Read the policy wording: result"),
  ).toBeDefined();
  expect(within(log).getByText("Pay the claim")).toBeDefined();
  expect(
    within(log).getByText(
      "Pay the claim: Refused (403): A payout needs sign-off",
    ),
  ).toBeDefined();
  expect(
    within(log).getByText("Approved; the payment waits for sign-off."),
  ).toBeDefined();
  expect(within(log).getByText("The agent failed: timeout")).toBeDefined();
  expect(within(log).getByText("unknown_tool")).toBeDefined();
  expect(screen.getByText("The agent is working on this claim.")).toBeDefined();
  expect(screen.queryByRole("button", { name: "Run the agent" })).toBeNull();
});

it("lets a handler sign off a payout over the limit", async () => {
  const waiting = claim({
    claim_id: "CLM-1003",
    status: "awaiting_sign_off",
    decision: APPROVED,
  });
  const fetchMock = show(waiting, [], {
    "POST /api/claims/CLM-1003/sign-off": waiting,
  });
  const panel = await screen.findByRole("region", { name: "Sign-off" });
  expect(screen.getByText("Waiting for a handler's sign-off")).toBeDefined();
  const button = within(panel).getByRole("button", {
    name: "Sign off and pay $3,750.00",
  });
  expect(button).toHaveProperty("disabled", true);
  await within(panel).findByRole("option", { name: "Dana Whitfield" });
  fireEvent.change(within(panel).getByLabelText("Handler"), {
    target: { value: "HND-01" },
  });
  fireEvent.click(button);
  await waitFor(() => {
    const call = fetchMock.mock.calls.find(
      ([path]) => path === "/api/claims/CLM-1003/sign-off",
    );
    expect(call?.[1]?.body).toBe(JSON.stringify({ handler_id: "HND-01" }));
  });
});

it("says why a sign-off failed", async () => {
  show(
    claim({
      claim_id: "CLM-1003",
      status: "awaiting_sign_off",
      decision: APPROVED,
    }),
  );
  const panel = await screen.findByRole("region", { name: "Sign-off" });
  await within(panel).findByRole("option", { name: "Dana Whitfield" });
  fireEvent.change(within(panel).getByLabelText("Handler"), {
    target: { value: "HND-01" },
  });
  fireEvent.click(within(panel).getByRole("button"));
  expect((await within(panel).findByRole("alert")).textContent).toBe(
    "Not found",
  );
});

it("shows a paid decision with its sign-off", async () => {
  show(
    claim({
      claim_id: "CLM-1003",
      status: "decided",
      decision: APPROVED,
      sign_off: {
        handler_id: "HND-01",
        handler_name: "Dana Whitfield",
        signed_off_at: "2026-12-12T22:15:00+00:00",
      },
      payment: { amount: 3750, paid_at: "2026-12-12T22:15:00+00:00" },
    }),
  );
  const decision = await screen.findByRole("region", { name: "Decision" });
  expect(within(decision).getByText("Approved")).toBeDefined();
  expect(within(decision).getByText("$3,750.00")).toBeDefined();
  expect(within(decision).getByText(APPROVED.reason)).toBeDefined();
  expect(
    within(decision).getByText("Section 7, Emergency Medical"),
  ).toBeDefined();
  expect(within(decision).getByText("Paid $3,750.00")).toBeDefined();
  expect(
    within(decision).getByText(/Signed off by Dana Whitfield/),
  ).toBeDefined();
  expect(screen.queryByRole("region", { name: "Sign-off" })).toBeNull();
});

it("shows an approval not yet paid", async () => {
  show(claim({ status: "decided", decision: { ...APPROVED, payout: 420 } }));
  expect(await screen.findByText("Not paid")).toBeDefined();
});

it("shows a decline without a payment", async () => {
  show(
    claim({
      status: "decided",
      decision: { ...APPROVED, decision: "decline", payout: 0 },
    }),
  );
  const decision = await screen.findByRole("region", { name: "Decision" });
  expect(within(decision).getByText("Declined")).toBeDefined();
  expect(within(decision).queryByText("Payment")).toBeNull();
});

it("says when a claim cannot be loaded", async () => {
  mockApi({});
  render(<ClaimPage claimId="CLM-9999" />);
  expect((await screen.findByRole("alert")).textContent).toContain(
    "This claim could not be loaded.",
  );
});
