import type { Outcome, Status } from "./api";

export const STATUSES: Status[] = [
  "waiting",
  "in_progress",
  "awaiting_sign_off",
  "decided",
];

export const STATUS_LABELS: Record<Status, string> = {
  waiting: "Waiting",
  in_progress: "In progress",
  awaiting_sign_off: "Waiting for sign-off",
  decided: "Decided",
};

export const DECISION_LABELS: Record<Outcome, string> = {
  approve: "Approved",
  decline: "Declined",
  refer: "Referred",
};

const money = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
});

const day = new Intl.DateTimeFormat("en-US", {
  month: "short",
  day: "numeric",
  year: "numeric",
  timeZone: "UTC",
});

const moment = new Intl.DateTimeFormat("en-US", {
  dateStyle: "medium",
  timeStyle: "short",
});

const clock = new Intl.DateTimeFormat("en-US", { timeStyle: "medium" });

export function formatClock(isoTime: string): string {
  return clock.format(new Date(isoTime));
}

export function formatMoney(amount: number): string {
  return money.format(amount);
}

export function formatDate(isoDate: string): string {
  return day.format(new Date(isoDate));
}

export function formatTime(isoTime: string): string {
  return moment.format(new Date(isoTime));
}

export function plainLabel(value: string): string {
  const words = value.replaceAll("_", " ");
  return words.charAt(0).toUpperCase() + words.slice(1);
}

export function decisionText(
  decision: Outcome | null,
  payout: number | null,
): string {
  if (decision === null) return "";
  if (decision === "approve" && payout !== null) {
    return `Approved, ${formatMoney(payout)}`;
  }
  return DECISION_LABELS[decision];
}
