import { act, render, screen } from "@testing-library/react";
import { expect, it } from "vitest";
import { App } from "./App";
import { mockApi } from "./testing";

it("opens on the queue", async () => {
  mockApi({ "/api/claims": [] });
  render(<App />);
  expect(
    await screen.findByRole("heading", { name: "Claims queue" }),
  ).toBeDefined();
  expect(
    screen.getByRole("link", { name: "Queue" }).getAttribute("aria-current"),
  ).toBe("page");
});

it("moves between pages with the hash", async () => {
  mockApi({ "/api/claims": [], "/api/instructions": { text: "Decide." } });
  render(<App />);
  await act(async () => {
    window.location.hash = "#/instructions";
    await new Promise((resolve) => setTimeout(resolve, 0));
  });
  expect(
    screen.getByRole("heading", { name: "Agent instructions" }),
  ).toBeDefined();
  expect(
    screen
      .getByRole("link", { name: "Instructions" })
      .getAttribute("aria-current"),
  ).toBe("page");
  await act(async () => {
    window.location.hash = "#/claims/CLM-1001";
    await new Promise((resolve) => setTimeout(resolve, 0));
  });
  expect(screen.getByRole("heading", { name: "CLM-1001" })).toBeDefined();
});
