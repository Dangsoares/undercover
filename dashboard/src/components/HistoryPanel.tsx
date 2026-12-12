import type { ClaimHistory } from "../api";
import { formatDate, formatMoney, plainLabel } from "../format";
import { useApi } from "../useApi";

export function HistoryPanel({ customerId }: Readonly<{ customerId: string }>) {
  const { data: history } = useApi<ClaimHistory>(
    `/api/customers/${customerId}/claim-history`,
    null,
  );
  if (!history) return null;

  return (
    <section className="panel" aria-label="Claim history">
      <h2>Claim history</h2>
      <p className="muted">
        Customer since {formatDate(history.customer_since)}
      </p>
      {history.previous_claims.length === 0 ? (
        <p>No earlier claims.</p>
      ) : (
        <ul className="history">
          {history.previous_claims.map((previous) => (
            <li key={previous.claim_id}>
              <span className="mono">{previous.claim_id}</span>,{" "}
              {formatDate(previous.filed_on)}, {plainLabel(previous.claim_type)}
              <div>{previous.summary}</div>
              <div className="muted">
                {plainLabel(previous.outcome)}, paid{" "}
                {formatMoney(previous.amount_paid)}
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
