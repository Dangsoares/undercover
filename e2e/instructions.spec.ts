import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

test("the agent's instructions are shown, read only", async ({ page }) => {
  const firstLine = readFileSync("backend/instructions.md", "utf8").split(
    "\n",
  )[0];
  await page.goto("/");
  await page.getByRole("link", { name: "Instructions" }).click();
  await expect(page.getByText(firstLine)).toBeVisible();
  await expect(page.getByText("Read only")).toBeVisible();
  await expect(page.getByRole("textbox")).toHaveCount(0);
  await expect(page.getByRole("button")).toHaveCount(0);
});
