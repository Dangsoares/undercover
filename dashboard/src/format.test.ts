import { expect, it } from "vitest";
import {
  decisionText,
  formatDate,
  formatMoney,
  formatTime,
  plainLabel,
} from "./format";

it("formats US dollars", () => {
  expect(formatMoney(1250)).toBe("$1,250.00");
  expect(formatMoney(0)).toBe("$0.00");
});

it("formats dates without shifting the day", () => {
  expect(formatDate("2026-06-24")).toBe("Jun 24, 2026");
});

it("formats times", () => {
  expect(formatTime("2026-12-12T22:12:00+00:00")).toMatch(/Dec 1[23], 2026/);
});

it("turns codes into plain labels", () => {
  expect(plainLabel("trip_delay")).toBe("Trip delay");
  expect(plainLabel("baggage")).toBe("Baggage");
});

it("describes decisions", () => {
  expect(decisionText(null, null)).toBe("");
  expect(decisionText("approve", 420)).toBe("Approved, $420.00");
  expect(decisionText("decline", 0)).toBe("Declined");
  expect(decisionText("refer", 0)).toBe("Referred");
});
