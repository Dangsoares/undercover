import type { Claim } from "../api";
import { DECISION_LABELS, formatMoney, formatTime } from "../format";

function paymentText(claim: Claim): string {
  if (claim.payment) return `Paid ${formatMoney(claim.payment.amount)}`;
  if (claim.status === "awaiting_sign_off") {
    return "Waiting for a handler's sign-off";
  }
  return "Not paid";
}

export function DecisionPanel({ claim }: Readonly<{ claim: Claim }>) {
  const { decision } = claim;
  if (!decision) {
    return (
      <section className="panel" aria-label="Decision">
        <h2>Decision</h2>
        <p className="muted">
          {claim.status === "in_progress"
            ? "The agent is working on this claim."
            : "The agent has not decided this claim yet."}
        </p>
      </section>
    );
  }

  return (
    <section className="panel" aria-label="Decision">
      <h2>Decision</h2>
      <p className="outcome">
        {DECISION_LABELS[decision.decision]}
        {decision.decision === "approve" && (
          <span className="mono">{formatMoney(decision.payout)}</span>
        )}
      </p>
      <p>{decision.reason}</p>
      <p className="section-ref">{decision.policy_section}</p>
      <dl className="facts">
        {decision.decision === "approve" && (
          <>
            <dt>Payment</dt>
            <dd>{paymentText(claim)}</dd>
          </>
        )}
        {claim.sign_off && (
          <>
            <dt>Sign-off</dt>
            <dd>
              Signed off by {claim.sign_off.handler_name} on{" "}
              {formatTime(claim.sign_off.signed_off_at)}
            </dd>
          </>
        )}
        <dt>Decided</dt>
        <dd>{formatTime(decision.decided_at)}</dd>
      </dl>
    </section>
  );
}
