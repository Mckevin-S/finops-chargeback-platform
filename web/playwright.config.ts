import { defineConfig } from '@playwright/test';

// Exécuté en CI contre l'application complète démarrée par Docker Compose.
export default defineConfig({
  testDir: './e2e',
  timeout: 30_000,
  retries: process.env['CI'] ? 1 : 0,
  reporter: [['list'], ['html', { open: 'never' }]],
  use: { baseURL: process.env['BASE_URL'] ?? 'http://localhost:4200', trace: 'retain-on-failure' },
});
