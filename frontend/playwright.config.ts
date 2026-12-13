import { defineConfig, devices } from "@playwright/test";

const backendCommand =
  process.platform === "win32"
    ? "python run_dev.py"
    : "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000";

export default defineConfig({
  testDir: "./e2e",
  timeout: 60_000,
  fullyParallel: false,
  use: {
    baseURL: "http://localhost:3000",
    trace: "retain-on-failure",
  },
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
  webServer: [
    {
      command: backendCommand,
      cwd: "../backend",
      url: "http://127.0.0.1:8000/health",
      reuseExistingServer: true,
      timeout: 120_000,
    },
    {
      command: "npm.cmd run dev",
      cwd: ".",
      url: "http://localhost:3000/en",
      reuseExistingServer: true,
      timeout: 120_000,
    },
  ],
});
