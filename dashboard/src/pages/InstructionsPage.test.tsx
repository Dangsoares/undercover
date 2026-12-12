import { render, screen } from "@testing-library/react";
import { expect, it } from "vitest";
import { mockApi } from "../testing";
import { InstructionsPage } from "./InstructionsPage";

it("shows the agent's instructions, read only", async () => {
  mockApi({ "/api/instructions": { text: "You are the UnderCover Agent." } });
  render(<InstructionsPage />);
  expect(
    await screen.findByText("You are the UnderCover Agent."),
  ).toBeDefined();
  expect(screen.getByText("Read only")).toBeDefined();
  expect(screen.queryByRole("textbox")).toBeNull();
  expect(screen.queryByRole("button")).toBeNull();
});

it("says when the backend is not responding", async () => {
  mockApi({});
  render(<InstructionsPage />);
  expect(await screen.findByRole("alert")).toBeDefined();
});
