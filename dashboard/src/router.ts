import { useSyncExternalStore } from "react";

export type Route =
  | { page: "queue" }
  | { page: "claim"; claimId: string }
  | { page: "instructions" };

export const links = {
  queue: "#/",
  instructions: "#/instructions",
  claim: (claimId: string) => `#/claims/${claimId}`,
};

export function parseRoute(hash: string): Route {
  const path = hash.replace(/^#/, "");
  const claim = /^\/claims\/([\w-]+)$/.exec(path);
  if (claim) return { page: "claim", claimId: claim[1] };
  if (path === "/instructions") return { page: "instructions" };
  return { page: "queue" };
}

function subscribe(onChange: () => void): () => void {
  window.addEventListener("hashchange", onChange);
  return () => {
    window.removeEventListener("hashchange", onChange);
  };
}

export function useRoute(): Route {
  return parseRoute(
    useSyncExternalStore(subscribe, () => window.location.hash),
  );
}
