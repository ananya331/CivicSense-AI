import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwind from '@tailwindcss/vite'

const proxy = {
  '^/api/(auth|complaints|reports|admin)(/|[?]|$)': {
    target: 'http://127.0.0.1:8000',
    changeOrigin: true,
    rewrite: (path: string) => path.slice(4),
  },
}
const headers = {
  'Referrer-Policy': 'no-referrer',
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Permissions-Policy': 'geolocation=(self), camera=(self), microphone=()',
}
export default defineConfig({
  plugins: [react(), tailwind()],
  server: { headers, host: '127.0.0.1', strictPort: true, proxy, cors: false },
  preview: {
    headers: {
      ...headers,
      'Content-Security-Policy':
        "default-src 'self'; img-src 'self' blob: data:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
    },
    host: '127.0.0.1',
    strictPort: true,
    proxy,
    cors: false,
  },
})
