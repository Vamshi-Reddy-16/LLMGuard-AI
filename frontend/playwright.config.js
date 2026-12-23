import { defineConfig } from 'playwright/test';
import { existsSync } from 'node:fs';

const python = existsSync('../.venv/bin/python') ? '../.venv/bin/python' : 'python';

export default defineConfig({
  testDir: './e2e',
  timeout: 30_000,
  use: { baseURL: 'http://127.0.0.1:4173', screenshot: 'only-on-failure', trace: 'retain-on-failure', ...(process.env.LLMGUARD_CHROMIUM_PATH ? { launchOptions: { executablePath: process.env.LLMGUARD_CHROMIUM_PATH } } : {}) },
  webServer: [
    { command: `LLMGUARD_FRONTEND_ORIGIN=http://127.0.0.1:4173 PYTHONPATH=../backend ${python} -m uvicorn llmguard.api:app --host 127.0.0.1 --port 8000`, url: 'http://127.0.0.1:8000/api/health', reuseExistingServer: true },
    { command: 'npm run dev -- --host 127.0.0.1 --port 4173', url: 'http://127.0.0.1:4173', reuseExistingServer: true },
  ],
});
