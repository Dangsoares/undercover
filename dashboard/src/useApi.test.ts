import { act, renderHook, waitFor } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { mockApi } from "./testing";
import { useApi } from "./useApi";

it("loads and polls", async () => {
  vi.useFakeTimers();
  const fetchMock = mockApi({ "/api/thing": { text: "hello" } });
  const { result } = renderHook(() => useApi("/api/thing", 2000));
  await act(async () => {
    await vi.advanceTimersByTimeAsync(0);
  });
  expect(result.current.data).toEqual({ text: "hello" });
  await act(async () => {
    await vi.advanceTimersByTimeAsync(4000);
  });
  expect(fetchMock).toHaveBeenCalledTimes(3);
});

it("loads once without polling, and again on reload", async () => {
  const fetchMock = mockApi({ "/api/thing": { text: "hello" } });
  const { result } = renderHook(() => useApi("/api/thing", null));
  await waitFor(() => {
    expect(result.current.data).toEqual({ text: "hello" });
  });
  act(() => {
    result.current.reload();
  });
  await waitFor(() => {
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });
});

it("reports a failure", async () => {
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("offline")));
  const { result } = renderHook(() => useApi("/api/thing", null));
  await waitFor(() => {
    expect(result.current.failed).toBe(true);
  });
});
