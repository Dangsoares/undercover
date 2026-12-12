import { useState } from "react";
import { type Claim, type Step, postJson } from "../api";
import { ActivityLog } from "../components/ActivityLog";
import { DecisionPanel } from "../components/DecisionPanel";
import { HistoryPanel } from "../components/HistoryPanel";
import { PolicyPanel } from "../components/PolicyPanel";
import { SignOffPanel } from "../components/SignOffPanel";
import { StatusBadge } from "../components/StatusBadge";
import { formatDate, formatMoney, plainLabel } from "../format";
import { links } from "../router";
import { POLL_MS, useApi } from "../useApi";

function RunButton({
  claimId,
  onStarted,
}: Readonly<{ claimId: string; onStarted: () => void }>) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const start = () => {
    setBusy(true);
    postJson(`/api/claims/${claimId}/run`, {}).then(
      onStarted,
      (failure: unknown) => {
        setError(failure instanceof Error ? failure.message : String(failure));
        setBusy(false);
      },
    );
  };

  return (
    <div className="run">
      <button type="button" onClick={start} disabled={busy}>
        Run the agent
      </button>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
    </div>
  );
}

function ClaimDetails({ claim }: Readonly<{ claim: Claim }>) {
  return (
    <section className="panel" aria-label="The claim">
      <h2>The claim</h2>
      <dl className="facts">
        <dt>Customer</dt>
        <dd>{claim.customer_name}</dd>
        <dt>Type</dt>
        <dd>{plainLabel(claim.claim_type)}</dd>
        <dt>Incident</dt>
        <dd>
          {formatDate(claim.incident_date)}, {claim.incident_location}
        </dd>
        <dt>Submitted</dt>
        <dd>{formatDate(claim.submitted_on)}</dd>
      </dl>
      <h3>The customer's story</h3>
      <p className="story">{claim.story}</p>
      <h3>Items claimed</h3>
      <table>
        <thead>
          <tr>
            <th>Item</th>
            <th>Category</th>
            <th className="amount">Amount</th>
          </tr>
        </thead>
        <tbody>
          {claim.items.map((item) => (
            <tr key={item.description}>
              <td>{item.description}</td>
              <td>{plainLabel(item.category)}</td>
              <td className="amount">{formatMoney(item.amount)}</td>
            </tr>
          ))}
        </tbody>
        <tfoot>
          <tr>
            <td colSpan={2}>Total claimed</td>
            <td className="amount">{formatMoney(claim.amount_claimed)}</td>
          </tr>
        </tfoot>
      </table>
      <h3>Documents</h3>
      <ul className="documents">
        {claim.documents.map((document) => (
          <li key={document.name}>
            <strong>{document.name}</strong>{" "}
            <span className="muted">{plainLabel(document.type)}</span>
            <p>{document.content}</p>
          </li>
        ))}
      </ul>
    </section>
  );
}

export function ClaimPage({ claimId }: Readonly<{ claimId: string }>) {
  const claim = useApi<Claim>(`/api/claims/${claimId}`, POLL_MS);
  const steps = useApi<Step[]>(`/api/claims/${claimId}/steps`, POLL_MS);
  const refresh = () => {
    claim.reload();
    steps.reload();
  };

  if (!claim.data) {
    return (
      <>
        <a className="back" href={links.queue}>
          Back to the queue
        </a>
        <h1 className="mono">{claimId}</h1>
        {claim.failed && (
          <p className="notice" role="alert">
            This claim could not be loaded. It may not exist, or the claims
            system is not responding.
          </p>
        )}
      </>
    );
  }
  const data = claim.data;

  return (
    <>
      <a className="back" href={links.queue}>
        Back to the queue
      </a>
      <div className="claim-head">
        <h1 className="mono">{data.claim_id}</h1>
        <StatusBadge status={data.status} />
        {data.status === "waiting" && (
          <RunButton claimId={data.claim_id} onStarted={refresh} />
        )}
      </div>
      <p className="lede">{data.summary}</p>
      <div className="claim-grid">
        <div className="stack">
          <ClaimDetails claim={data} />
          <PolicyPanel policyId={data.policy_id} />
          <HistoryPanel customerId={data.customer_id} />
        </div>
        <div className="stack">
          <DecisionPanel claim={data} />
          {data.status === "awaiting_sign_off" && data.decision && (
            <SignOffPanel
              claimId={data.claim_id}
              payout={data.decision.payout}
              onSignedOff={refresh}
            />
          )}
          <ActivityLog steps={steps.data ?? []} />
        </div>
      </div>
    </>
  );
}
