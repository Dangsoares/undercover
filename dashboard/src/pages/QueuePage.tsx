import type { ClaimSummary } from "../api";
import { StatusBadge } from "../components/StatusBadge";
import { Unavailable } from "../components/Unavailable";
import {
  STATUS_LABELS,
  STATUSES,
  decisionText,
  formatDate,
  formatMoney,
  plainLabel,
} from "../format";
import { links } from "../router";
import { POLL_MS, useApi } from "../useApi";

export function QueuePage() {
  const { data: claims, failed } = useApi<ClaimSummary[]>(
    "/api/claims",
    POLL_MS,
  );

  return (
    <>
      <h1>Claims queue</h1>
      <p className="lede">
        Every claim and where it stands. The page updates as the agent works.
      </p>
      {failed && <Unavailable />}
      {claims && (
        <>
          <section className="tiles" aria-label="Claims by status">
            {STATUSES.map((status) => (
              <p key={status} className={`tile status-${status}`}>
                <span className="count">
                  {claims.filter((claim) => claim.status === status).length}
                </span>
                <span className="label">{STATUS_LABELS[status]}</span>
              </p>
            ))}
          </section>
          <section className="panel">
            <table className="queue">
              <thead>
                <tr>
                  <th>Claim</th>
                  <th>Customer</th>
                  <th>Type</th>
                  <th>Submitted</th>
                  <th className="amount">Claimed</th>
                  <th>Status</th>
                  <th>Decision</th>
                </tr>
              </thead>
              <tbody>
                {claims.map((claim) => (
                  <tr key={claim.claim_id}>
                    <td>
                      <a href={links.claim(claim.claim_id)}>{claim.claim_id}</a>
                      <div className="muted">{claim.summary}</div>
                    </td>
                    <td>{claim.customer_name}</td>
                    <td>{plainLabel(claim.claim_type)}</td>
                    <td className="nowrap">{formatDate(claim.submitted_on)}</td>
                    <td className="amount">
                      {formatMoney(claim.amount_claimed)}
                    </td>
                    <td>
                      <StatusBadge status={claim.status} />
                    </td>
                    <td className="nowrap">
                      {decisionText(claim.decision, claim.payout)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        </>
      )}
    </>
  );
}
