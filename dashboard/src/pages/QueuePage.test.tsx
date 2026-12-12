import { render, screen, within } from "@testing-library/react";
import { expect, it } from "vitest";
import { mockApi, summary } from "../testing";
import { QueuePage } from "./QueuePage";

it("shows each claim and the count in each status", async () => {
  mockApi({
    "/api/claims": [
      summary(),
      summary({
        claim_id: "CLM-1003",
        customer_name: "Ana Souza",
        claim_type: "emergency_medical",
        amount_claimed: 3800,
        status: "awaiting_sign_off",
        decision: "approve",
        payout: 3750,
      }),
      summary({ claim_id: "CLM-1005", status: "in_progress" }),
      summary({
        claim_id: "CLM-1013",
        status: "decided",
        decision: "decline",
        payout: 0,
      }),
    ],
  });
  render(<QueuePage />);

  const link = await screen.findByRole("link", { name: "CLM-1003" });
  expect(link.getAttribute("href")).toBe("#/claims/CLM-1003");
  expect(screen.getAllByRole("row")).toHaveLength(5);

  const tiles = screen.getByRole("region", { name: "Claims by status" });
  expect(within(tiles).getByText("Waiting").previousSibling?.textContent).toBe(
    "1",
  );
  expect(
    within(tiles).getByText("Waiting for sign-off").parentElement?.className,
  ).toBe("tile status-awaiting_sign_off");

  const row = screen.getByRole("row", { name: /CLM-1003/ });
  expect(within(row).getByText("Emergency medical")).toBeDefined();
  expect(within(row).getByText("$3,800.00")).toBeDefined();
  expect(within(row).getByText("Approved, $3,750.00")).toBeDefined();
  expect(within(row).getByText("Waiting for sign-off").className).toContain(
    "status-awaiting_sign_off",
  );
  expect(
    within(screen.getByRole("row", { name: /CLM-1013/ })).getByText("Declined"),
  ).toBeDefined();
  expect(
    within(screen.getByRole("row", { name: /CLM-1005/ })).getByText(
      "In progress",
    ),
  ).toBeDefined();
});

it("says when the backend is not responding", async () => {
  mockApi({});
  render(<QueuePage />);
  expect(await screen.findByRole("alert")).toBeDefined();
});
