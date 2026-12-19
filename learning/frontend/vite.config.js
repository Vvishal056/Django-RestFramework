import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// The Django dev server (daphne) runs on :8000. Everything is proxied through
// Vite so the browser only ever talks to http://localhost:5173 and no CORS /
// CSRF configuration is needed on the Django side.
//
// Point these elsewhere with VITE_API_BASE / VITE_WS_BASE if you ever serve
// the frontend from a different host than the proxy.
const BACKEND = process.env.VITE_BACKEND_ORIGIN || 'http://127.0.0.1:8000'
const BACKEND_WS = BACKEND.replace(/^http/, 'ws')

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/auth': { target: BACKEND, changeOrigin: true },
      '/chat': { target: BACKEND, changeOrigin: true },
      '/ws': { target: BACKEND_WS, ws: true },
    },
  },
})
