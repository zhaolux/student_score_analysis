import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (!id.includes('node_modules')) {
            return undefined
          }

          if (id.includes('vue-router')) {
            return 'vue-router'
          }

          if (id.includes('axios')) {
            return 'axios'
          }

          if (id.includes('dayjs')) {
            return 'dayjs'
          }

          if (id.includes('vue-echarts')) {
            return 'charts-vue'
          }

          if (id.includes('zrender')) {
            return 'zrender'
          }

          if (id.includes('echarts')) {
            return 'charts'
          }

          if (id.includes('/vue/dist/') || id.includes('/@vue/')) {
            return 'vue'
          }

          return undefined
        },
      },
    },
  },
  server: {
    host: '0.0.0.0',
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://backend:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})
