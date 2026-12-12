import { act, renderHook } from "@testing-library/react";
import { expect, it } from "vitest";
import { links, parseRoute, useRoute } from "./router";
import "./testing";

it("parses routes", () => {
  expect(parseRoute("")).toEqual({ page: "queue" });
  expect(parseRoute("#/")).toEqual({ page: "queue" });
  expect(parseRoute("#/claims/CLM-1001")).toEqual({
    page: "claim",
    claimId: "CLM-1001",
  });
  expect(parseRoute("#/instructions")).toEqual({ page: "instructions" });
  expect(parseRoute("#/nowhere")).toEqual({ page: "queue" });
});

it("builds links", () => {
  expect(links.claim("CLM-1001")).toBe("#/claims/CLM-1001");
});

it("follows the hash", async () => {
  const { result } = renderHook(() => useRoute());
  expect(result.current).toEqual({ page: "queue" });
  await act(async () => {
    window.location.hash = links.instructions;
    await new Promise((resolve) => setTimeout(resolve, 0));
  });
  expect(result.current).toEqual({ page: "instructions" });
});
