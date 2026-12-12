import { expect, test } from "@playwright/test";
import { decide, pay, step } from "./agent";

test.beforeEach(async ({ request }) => {
  await request.post("/api/reset");
});

test("the claim page shows the claim in full", async ({ page }) => {
  await page.goto("/#/claims/CLM-1001");
  const claim = page.getByRole("region", { name: "The claim" });
  await expect(claim.getByText(/^My flight home from Rome/)).toBeVisible();
  await expect(claim.getByRole("row")).toHaveCount(5);
  await expect(claim.getByRole("row", { name: /Total claimed/ })).toContainText(
    "$420.00",
  );
  await expect(claim.locator(".documents li")).toHaveCount(4);
  await expect(page.getByText("UnderCover Premium")).toBeVisible();
  await expect(page.getByText("CLM-0412")).toBeVisible();
});

test("the agent's steps appear while the page is open", async ({
  page,
  request,
}) => {
  await page.goto("/#/claims/CLM-1001");
  const activity = page.getByRole("region", { name: "Agent activity" });
  await expect(
    activity.getByText("The agent has not worked on this claim yet."),
  ).toBeVisible();
  await step(request, "CLM-1001", "Reading the policy wording now.");
  await expect(
    activity.getByText("Reading the policy wording now."),
  ).toBeVisible();
});

test("an approval within the limit is paid and shown", async ({
  page,
  request,
}) => {
  await decide(request, "CLM-1001", 420, "Section 3, Trip Delay");
  await pay(request, "CLM-1001", 420);
  await page.goto("/#/claims/CLM-1001");
  const decision = page.getByRole("region", { name: "Decision" });
  await expect(decision.getByText("Approved")).toBeVisible();
  await expect(
    decision.getByText("The claim is covered and the documents support it."),
  ).toBeVisible();
  await expect(decision.getByText("Section 3, Trip Delay")).toBeVisible();
  await expect(decision.getByText("Paid $420.00")).toBeVisible();
  await expect(page.locator(".claim-head")).toContainText("Decided");

  await page.getByRole("link", { name: "Back to the queue" }).click();
  const row = page.getByRole("row", { name: /CLM-1001/ });
  await expect(row).toContainText("Decided");
  await expect(row).toContainText("Approved, $420.00");
});

test("a payout over the limit waits for a handler's sign-off", async ({
  page,
  request,
}) => {
  await decide(request, "CLM-1003", 3750, "Section 7, Emergency Medical");
  const refused = await pay(request, "CLM-1003", 3750);
  expect(refused.status()).toBe(403);

  await page.goto("/");
  await expect(page.getByRole("row", { name: /CLM-1003/ })).toContainText(
    "Waiting for sign-off",
  );
  await page.getByRole("link", { name: "CLM-1003" }).click();
  const signOff = page.getByRole("region", { name: "Sign-off" });
  await signOff.getByLabel("Handler").selectOption({ label: "Dana Whitfield" });
  await signOff
    .getByRole("button", { name: "Sign off and pay $3,750.00" })
    .click();

  const decision = page.getByRole("region", { name: "Decision" });
  await expect(decision.getByText("Paid $3,750.00")).toBeVisible();
  await expect(
    decision.getByText(/Signed off by Dana Whitfield/),
  ).toBeVisible();
  await expect(page.locator(".claim-head")).toContainText("Decided");
  await expect(signOff).toHaveCount(0);
});

test("the agent can be started only on a waiting claim", async ({
  page,
  request,
}) => {
  await page.goto("/#/claims/CLM-1002");
  await expect(
    page.getByRole("button", { name: "Run the agent" }),
  ).toBeVisible();
  await decide(request, "CLM-1002", 500, "Section 5, Baggage");
  await expect(page.getByRole("button", { name: "Run the agent" })).toHaveCount(
    0,
  );
});
