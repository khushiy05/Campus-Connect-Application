import { fileURLToPath, URL } from 'node:url'

import vue from '@vitejs/plugin-vue'
import vueJsx from '@vitejs/plugin-vue-jsx'
import { defineConfig } from 'vite'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig({
  base: process.env.NODE_ENV === 'production' ? '/expertise/' : '/',
  plugins: [
    {
      // In the production build, call the API on the same domain
      name: 'same-origin-api',
      apply: 'build',
      enforce: 'pre',
      transform(code, id) {
        if (id.includes('/src/')) return code.replaceAll('http://127.0.0.1:5000', '')
      },
    },
    vue(), vueJsx(), vueDevTools(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    host: '127.0.0.1',
    port: 5176,
    strictPort: true,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:5000',
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: '../static/expertise',
    emptyOutDir: true,
  },
})
