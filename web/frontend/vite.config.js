// vite.config.js
import { defineConfig } from 'vite'
import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/api'      : 'http://localhost:8000',
      '/leagues'  : 'http://localhost:8000',
      '/teams'    : 'http://localhost:8000',
      '/players'  : 'http://localhost:8000',
      '/roles'    : 'http://localhost:8000',
      '/positions'  : 'http://localhost:8000',
      '/positions_in_match': 'http://localhost:8000',
      '/matches'  : 'http://localhost:8000',
      '/ratings'  : 'http://localhost:8000',
      "/recommendation": "http://localhost:8000",
    },
  },
})

