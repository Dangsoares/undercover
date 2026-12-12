import type { Policy } from "../api";
import { formatDate, formatMoney, plainLabel } from "../format";
import { useApi } from "../useApi";

export function PolicyPanel({ policyId }: Readonly<{ policyId: string }>) {
  const { data: policy } = useApi<Policy>(`/api/policies/${policyId}`, null);
  if (!policy) return null;
  const { trip } = policy;

  return (
    <section className="panel" aria-label="Policy">
      <h2>Policy</h2>
      <dl className="facts">
        <dt>Policy</dt>
        <dd className="mono">{policy.policy_id}</dd>
        <dt>Plan</dt>
        <dd>{policy.plan_details.name}</dd>
        <dt>Add-ons</dt>
        <dd>
          {policy.add_ons.length > 0
            ? policy.add_ons.map(plainLabel).join(", ")
            : "None"}
        </dd>
        <dt>Trip</dt>
        <dd>
          {trip.destination}, {formatDate(trip.departs_on)} to{" "}
          {formatDate(trip.returns_on)}
        </dd>
        <dt>Trip cost</dt>
        <dd className="mono">{formatMoney(trip.trip_cost)}</dd>
        <dt>Travelers</dt>
        <dd>{policy.travelers.join(", ")}</dd>
        <dt>Bought</dt>
        <dd>{formatDate(policy.purchased_on)}</dd>
      </dl>
    </section>
  );
}
