import { defineConfig, devices } from '@playwright/test';
import path from 'node:path';
import { API_PORT, API_URL, WEB_PORT, WEB_URL } from './utils/constants';

const rootDir = path.resolve(__dirname, '..');

export default defineConfig({
  testDir: './tests',
  fullyParallel: false,
  workers: 1,                      // tests share one database
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: [['list'], ['html', { open: 'never' }]],
  metadata: { project: 'helpdesk-ticket-system', browser: 'chromium' }, // set explicitly, no machine details
  use: {
    baseURL: WEB_URL,
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    { name: 'setup', testMatch: /auth\.setup\.ts/ },
    {
      name: 'chromium',
      testMatch: /ui\/.*\.spec\.ts/,
      use: { ...devices['Desktop Chrome'] },
      dependencies: ['setup'],
    },
    {
      name: 'api',
      testMatch: /api\/.*\.api\.spec\.ts/,
      use: { baseURL: API_URL },
      dependencies: ['setup'],
    },
  ],
  webServer: [
    {
      // Migrate a separate SQLite file, then start the API with the test reset endpoint enabled.
      command: `node scripts/py.mjs -m alembic upgrade head && node scripts/py.mjs -m uvicorn app.main:app --host 127.0.0.1 --port ${API_PORT}`,
      cwd: rootDir,
      url: `${API_URL}/api/health`,
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
      env: {
        E2E: 'true',
        DATABASE_URL: 'sqlite:///./e2e.db',
        JWT_SECRET: 'e2e-secret',
        BCRYPT_ROUNDS: '4',
        CORS_ORIGINS: WEB_URL,
      },
    },
    {
      command: `npm --prefix frontend run dev -- --port ${WEB_PORT} --strictPort`,
      cwd: rootDir,
      url: WEB_URL,
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
      env: { VITE_API_PROXY_TARGET: API_URL },
    },
  ],
});
