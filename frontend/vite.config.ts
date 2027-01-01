import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

const backend = process.env.BACKEND_URL ?? 'http://127.0.0.1:8000';

export default defineConfig({
  plugins: [react()],
  // The aliases live in tsconfig.app.json, so editors, tsc and Vite agree.
  resolve: { tsconfigPaths: true },
  server: {
    allowedHosts: ['.trycloudflare.com'],
    // Django checks the Host header, so it must see the address of the browser.
    proxy: Object.fromEntries(
      ['/api', '/admin', '/static'].map((path) => [path, { target: backend }]),
    ),
  },
  // emulator.html is not an entry point here, so it never gets into the build.
  build: { chunkSizeWarningLimit: 700 },
});
