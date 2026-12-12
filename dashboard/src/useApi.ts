import { useEffect, useState } from "react";
import { getJson } from "./api";

export const POLL_MS = 2000;

export interface ApiState<T> {
  data: T | undefined;
  failed: boolean;
  reload: () => void;
}

export function useApi<T>(path: string, pollMs: number | null): ApiState<T> {
  const [data, setData] = useState<T>();
  const [failed, setFailed] = useState(false);
  const [version, setVersion] = useState(0);

  useEffect(() => {
    let active = true;
    const load = () => {
      getJson<T>(path).then(
        (value) => {
          if (!active) return;
          setData(value);
          setFailed(false);
        },
        () => {
          if (active) setFailed(true);
        },
      );
    };
    load();
    const timer = pollMs === null ? undefined : setInterval(load, pollMs);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [path, pollMs, version]);

  return {
    data,
    failed,
    reload: () => {
      setVersion((current) => current + 1);
    },
  };
}
