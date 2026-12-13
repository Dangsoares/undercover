import { execSync } from "node:child_process";

function macosMajor() {
  if (process.platform !== "darwin") {
    return undefined;
  }
  try {
    const version = execSync("sw_vers -productVersion", { encoding: "utf8" }).trim();
    return Number(version.split(".")[0]);
  } catch {
    return undefined;
  }
}

const major = macosMajor();
if (major !== undefined && major < 14) {
  console.warn(
    "Playwright does not ship Chromium for macOS 13 or older. e2e tests use Google Chrome (channel: chrome).",
  );
  process.exit(0);
}

execSync("playwright install chromium", { stdio: "inherit" });