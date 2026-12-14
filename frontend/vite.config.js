import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  // 优先使用 Actions 注入的路径，本地开发则回退到 '/AI/'
  base: process.env.VITE_BASE_URL || '/AI/', 
})