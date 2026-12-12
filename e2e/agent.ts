import type { APIRequestContext } from "@playwright/test";

// Plays the agent's part through the API, so no test calls a model.

export async function step(
  request: APIRequestContext,
  claimId: string,
  text: string,
) {
  return request.post(`/api/claims/${claimId}/steps`, {
    data: { thread_id: "e2e", kind: "message", text },
  });
}

export async function decide(
  request: APIRequestContext,
  claimId: string,
  payout: number,
  section: string,
) {
  return request.post(`/api/claims/${claimId}/decision`, {
    data: {
      decision: "approve",
      payout,
      reason: "The claim is covered and the documents support it.",
      policy_section: section,
    },
  });
}

export async function pay(
  request: APIRequestContext,
  claimId: string,
  amount: number,
) {
  return request.post(`/api/claims/${claimId}/payment`, { data: { amount } });
}
