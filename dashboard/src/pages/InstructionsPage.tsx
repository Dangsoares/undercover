import type { Text } from "../api";
import { Unavailable } from "../components/Unavailable";
import { useApi } from "../useApi";

export function InstructionsPage() {
  const { data, failed } = useApi<Text>("/api/instructions", null);

  return (
    <>
      <h1>Agent instructions</h1>
      <p className="lede">What the UnderCover Agent follows on every claim.</p>
      {failed && <Unavailable />}
      {data && (
        <section className="panel">
          <span className="read-only">Read only</span>
          <pre className="instructions">{data.text}</pre>
        </section>
      )}
    </>
  );
}
