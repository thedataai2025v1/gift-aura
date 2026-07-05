import { defineConfig, devices } from "@playwright/test";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, "..", "..");

export default defineConfig({
  testDir: "./tests",
  fullyParallel: false,
  retries: 0,
  reporter: [["list"]],
  timeout: 30_000,
  use: {
    trace: "retain-on-failure",
  },
  webServer: [
    {
      command: `"${path.join(repoRoot, "backend", ".venv", "Scripts", "python.exe")}" e2e_server.py`,
      cwd: path.join(repoRoot, "backend"),
      url: "http://127.0.0.1:8000/health",
      timeout: 60_000,
      reuseExistingServer: false,
    },
    {
      command: "pnpm --filter @giftaura/customer dev",
      cwd: repoRoot,
      url: "http://localhost:5173",
      timeout: 60_000,
      reuseExistingServer: false,
    },
    {
      command: "pnpm --filter @giftaura/admin dev",
      cwd: repoRoot,
      url: "http://localhost:5174",
      timeout: 60_000,
      reuseExistingServer: false,
    },
  ],
  projects: [
    {
      name: "customer",
      testMatch: /customer\/.*\.spec\.ts/,
      use: { ...devices["Desktop Chrome"], baseURL: "http://localhost:5173" },
    },
    {
      name: "admin",
      testMatch: /admin\/.*\.spec\.ts/,
      use: { ...devices["Desktop Chrome"], baseURL: "http://localhost:5174" },
    },
  ],
});
