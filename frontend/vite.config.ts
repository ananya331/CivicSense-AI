import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwind from '@tailwindcss/vite'

const proxy = {
  '^/api/auth/[a-z]+$': {
    target: 'http://127.0.0.1:8000',
    changeOrigin: true,
    rewrite: (path: string) => path.slice(4),
  },
}
export default defineConfig({
  plugins: [react(), tailwind()],
  server: { host: '127.0.0.1', strictPort: true, proxy, cors: false },
  preview: { host: '127.0.0.1', strictPort: true, proxy, cors: false },
})
