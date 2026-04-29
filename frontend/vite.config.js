import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  base: '/',  // 根路径部署
  server: {
    proxy: {
      // 开发环境代理配置，避免 CORS 问题
      '/math-api': {
        target: 'http://localhost:5002',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/math-api/, '')
      }
    }
  }
})
