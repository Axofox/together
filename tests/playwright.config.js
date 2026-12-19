// Smoke tests for the web game. Run from tests/: npm test
// Serves site/ locally and blocks Supabase, so the game runs in solo mode
// (no test players end up in the real database).
const { defineConfig } = require('@playwright/test');

module.exports = defineConfig({
  testDir: '.',
  testMatch: '*.spec.js',
  timeout: 180_000,            // WebGL without a GPU is slow
  expect: { timeout: 10_000 },
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [['list'], ['html', { open: 'never' }]] : 'list',
  use: {
    baseURL: 'http://127.0.0.1:4173',
    viewport: { width: 1280, height: 800 },
    // PW_CHANNEL=chrome uses an installed Chrome instead of Playwright's own browser
    channel: process.env.PW_CHANNEL || undefined,
    launchOptions: { args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] },
    screenshot: 'only-on-failure',
    trace: 'retain-on-failure',
  },
  webServer: {
    stdout: "ignore", stderr: "ignore",
    command: 'python3 -m http.server 4173 --bind 127.0.0.1 --directory ../site',
    url: 'http://127.0.0.1:4173/index.html',
    reuseExistingServer: !process.env.CI,
  },
});
