import { execSync } from "node:child_process";
import { defineConfig } from "@playwright/test";

function useSystemChrome(): boolean {
  if (process.platform !== "darwin") {
    return false;
  }
  try {
    const version = execSync("/usr/bin/sw_vers -productVersion", {
      encoding: "utf8",
    }).trim();
    const major = Number(version.split(".")[0]);
    return major < 14;
  } catch {
    return false;
  }
}

const systemChrome = useSystemChrome();

// The end-to-end tests run their own servers and database, so they never
// touch the data that `npm run dev` uses.
const backend = "http://127.0.0.1:8001";

export default defineConfig({
  testDir: "e2e",
  outputDir: "e2e/test-results",
  reporter: "list",
  workers: 1,
  use: {
    baseURL: "http://localhost:5174",
    ...(systemChrome ? { channel: "chrome" } : {}),
  },
  webServer: [
    {
      command: "uv run -m uvicorn backend.main:app --port 8001",
      url: `${backend}/api/health`,
      env: { UNDERCOVER_DB: "e2e/undercover-e2e.db" },
    },
    {
      command: "npx vite dashboard --port 5174 --strictPort",
      url: "http://localhost:5174",
      env: { UNDERCOVER_API: backend },
    },
  ],
});
