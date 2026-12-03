import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // listen on 0.0.0.0, so the port is reachable from outside the container
    port: 3000,
    strictPort: true,
  },
  test: {
    environment: 'jsdom',
    globals: true, // lets Testing Library clean up the page after every test
    setupFiles: './src/setupTests.js',
  },
});
