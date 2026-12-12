import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Development proxy: the browser only ever talks to the Vite server (http://localhost:5173).
// Any request whose path starts with /api is forwarded by Vite to the FastAPI backend.
// Because the browser sees one origin, no CORS settings are needed in the backend.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': 'http://127.0.0.1:8000',
    },
  },
  // Frontend tests (npm test): run in a simulated browser page (jsdom), no backend needed.
  test: {
    environment: 'jsdom',
  },
})
