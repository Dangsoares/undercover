import { type SyntheticEvent, useState } from "react";
import { type Claim, type Handler, postJson } from "../api";
import { formatMoney } from "../format";
import { useApi } from "../useApi";

interface Props {
  claimId: string;
  payout: number;
  onSignedOff: () => void;
}

export function SignOffPanel({
  claimId,
  payout,
  onSignedOff,
}: Readonly<Props>) {
  const { data: handlers } = useApi<Handler[]>("/api/handlers", null);
  const [handlerId, setHandlerId] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const signOff = (event: SyntheticEvent) => {
    event.preventDefault();
    setBusy(true);
    postJson<Claim>(`/api/claims/${claimId}/sign-off`, {
      handler_id: handlerId,
    }).then(onSignedOff, (failure: unknown) => {
      setError(failure instanceof Error ? failure.message : String(failure));
      setBusy(false);
    });
  };

  return (
    <section className="panel sign-off" aria-label="Sign-off">
      <h2>Sign-off needed</h2>
      <p>
        The agent approved {formatMoney(payout)}. A payout over $1,000.00 is
        paid only after a handler signs it off.
      </p>
      <form onSubmit={signOff}>
        <label htmlFor="handler">Handler</label>
        <select
          id="handler"
          value={handlerId}
          onChange={(event) => {
            setHandlerId(event.target.value);
          }}
        >
          <option value="">Choose your name</option>
          {handlers?.map((handler) => (
            <option key={handler.handler_id} value={handler.handler_id}>
              {handler.name}
            </option>
          ))}
        </select>
        <button type="submit" disabled={handlerId === "" || busy}>
          Sign off and pay {formatMoney(payout)}
        </button>
      </form>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
    </section>
  );
}
