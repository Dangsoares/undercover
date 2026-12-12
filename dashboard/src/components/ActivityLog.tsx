import type { Step } from "../api";
import { formatClock } from "../format";

const TOOL_LABELS: Record<string, string> = {
  get_claim: "Read the claim",
  get_policy: "Read the policy",
  get_claim_history: "Read the claim history",
  get_policy_wording: "Read the policy wording",
  record_decision: "Record the decision",
  pay_claim: "Pay the claim",
};

function toolLabel(name: string): string {
  return TOOL_LABELS[name] ?? name;
}

function Entry({ step }: Readonly<{ step: Step }>) {
  const [first, ...rest] = step.text.split("\n");
  const detail = rest.join("\n");

  switch (step.kind) {
    case "tool_call":
      return (
        <>
          <strong>{toolLabel(first)}</strong>
          {detail && (
            <details>
              <summary>Details</summary>
              <pre>{detail}</pre>
            </details>
          )}
        </>
      );
    case "tool_result":
      if (detail.startsWith("Refused")) {
        return (
          <span className="error">
            {toolLabel(first)}: {detail}
          </span>
        );
      }
      return (
        <details>
          <summary>{toolLabel(first)}: result</summary>
          <pre>{detail}</pre>
        </details>
      );
    case "message":
      return <q className="agent-says">{step.text}</q>;
    case "error":
      return <span className="error">{step.text}</span>;
    case "status":
      return <span className="muted">{step.text}</span>;
  }
}

export function ActivityLog({ steps }: Readonly<{ steps: Step[] }>) {
  return (
    <section className="panel" aria-label="Agent activity">
      <h2>Agent activity</h2>
      {steps.length === 0 ? (
        <p className="muted">The agent has not worked on this claim yet.</p>
      ) : (
        <ol className="activity" aria-live="polite">
          {steps.map((step) => (
            <li key={step.step_id} className={`step step-${step.kind}`}>
              <time className="mono muted" dateTime={step.created_at}>
                {formatClock(step.created_at)}
              </time>
              <div>
                <Entry step={step} />
              </div>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
