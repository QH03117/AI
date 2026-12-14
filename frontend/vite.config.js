import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  base: '/AI/', // ⚠️ 仓库名为 AI，前后必须带斜杠
})