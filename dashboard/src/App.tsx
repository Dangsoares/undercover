import { InstructionsPage } from "./pages/InstructionsPage";
import { QueuePage } from "./pages/QueuePage";
import { type Route, links, useRoute } from "./router";

function Page({ route }: Readonly<{ route: Route }>) {
  switch (route.page) {
    case "claim":
      return <h1 className="mono">{route.claimId}</h1>;
    case "instructions":
      return <InstructionsPage />;
    case "queue":
      return <QueuePage />;
  }
}

export function App() {
  const route = useRoute();
  const onInstructions = route.page === "instructions";

  return (
    <div className="shell">
      <header className="masthead">
        <a className="wordmark" href={links.queue}>
          <strong>UnderCover</strong>
          <em>Claims, straight through.</em>
        </a>
        <nav className="nav" aria-label="Main">
          <a
            href={links.queue}
            aria-current={onInstructions ? undefined : "page"}
          >
            Queue
          </a>
          <a
            href={links.instructions}
            aria-current={onInstructions ? "page" : undefined}
          >
            Instructions
          </a>
        </nav>
      </header>
      <main>
        <Page route={route} />
      </main>
    </div>
  );
}
