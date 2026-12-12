import { cleanup } from "@testing-library/react";
import { afterEach, vi } from "vitest";
import type { ClaimSummary } from "./api";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.useRealTimers();
  window.location.hash = "";
});

export function mockApi(responses: Record<string, unknown>) {
  const fetchMock = vi.fn((path: string, init?: RequestInit) => {
    const body =
      responses[`${init?.method ?? "GET"} ${path}`] ?? responses[path];
    const response =
      body === undefined
        ? new Response(JSON.stringify({ detail: "Not found" }), { status: 404 })
        : new Response(JSON.stringify(body));
    return Promise.resolve(response);
  });
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

export function summary(overrides: Partial<ClaimSummary> = {}): ClaimSummary {
  return {
    claim_id: "CLM-1001",
    customer_name: "Maya Patel",
    claim_type: "trip_delay",
    submitted_on: "2026-06-24",
    amount_claimed: 420,
    summary: "Flight home canceled by the airline",
    status: "waiting",
    decision: null,
    payout: null,
    ...overrides,
  };
}
