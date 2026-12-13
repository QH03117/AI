<template>
  <div class="interview-container">
    <h2>面试进行中...</h2>
    <div class="chat-box">
      <div v-for="(msg, idx) in messages" :key="idx" :class="['msg', msg.role]">
        {{ msg.content }}
      </div>
    </div>
    <div class="input-area">
      <input v-model="inputText" @keyup.enter="send" placeholder="输入回答..." />
      <button @click="send">发送</button>
      <button @click="finish" style="background: #ff4d4f; color: white;">结束并看报告</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const messages = ref([])
const inputText = ref('')
const sessionId = ref('')
const API_BASE = 'http://127.0.0.1:8000'

onMounted(async () => {
  const job = route.query.job || 'java_backend'
  const res = await axios.post(`${API_BASE}/api/interview/start`, { job_type: job })
  sessionId.value = res.data.session_id
  messages.value.push({ role: 'ai', content: res.data.message })
})

const send = async () => {
  if (!inputText.value) return
  messages.value.push({ role: 'user', content: inputText.value })
  const text = inputText.value
  inputText.value = ''
  
  const res = await axios.post(`${API_BASE}/api/interview/chat`, {
    session_id: sessionId.value,
    user_text: text
  })
  messages.value.push({ role: 'ai', content: res.data.reply })
}

const finish = async () => {
  const res = await axios.post(`${API_BASE}/api/interview/report?session_id=${sessionId.value}`)
  localStorage.setItem('interview_report', JSON.stringify(res.data.report))
  router.push('/report')
}
</script>

<style scoped>
.interview-container { padding: 20px; max-width: 800px; margin: 0 auto; }
.chat-box { height: 400px; overflow-y: auto; background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
.msg { margin-bottom: 15px; padding: 10px; border-radius: 6px; max-width: 70%; }
.ai { background: #e6f7ff; align-self: flex-start; }
.user { background: #f6ffed; margin-left: auto; }
.input-area { display: flex; gap: 10px; }
.input-area input { flex: 1; padding: 10px; border: 1px solid #ccc; border-radius: 4px; }
</style>