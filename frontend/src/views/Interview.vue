<template>
  <div class="page-wrapper">
    <!-- 1. 星空背景层 (复用首页特效) -->
    <div class="stars-container">
      <div class="star star-1"></div>
      <div class="star star-2"></div>
      <div class="star star-3"></div>
    </div>

    <!-- 2. 聊天卡片 -->
    <div class="chat-card">
      
      <!-- 顶部状态栏 -->
      <div class="header">
        <h2>🎤 AI 智能模拟面试</h2>
        <div class="header-right">
          <div class="status">
            <span class="status-dot"></span> 面试官在线
          </div>
          <button class="exit-btn" @click="exitInterview">退出</button>
        </div>
      </div>

      <!-- 聊天区域 -->
      <div class="chat-box">
        <div v-for="(msg, idx) in messages" :key="idx" :class="['msg', msg.role]">
          <div v-if="msg.role === 'ai'" class="avatar ai-avatar">🤖</div>
          <div class="bubble">{{ msg.content }}</div>
          <div v-if="msg.role === 'user'" class="avatar user-avatar">🙋‍♂️</div>
        </div>
      </div>

      <!-- 底部输入区 -->
      <div class="input-area">
        <input 
          v-model="inputText" 
          @keyup.enter="send" 
          placeholder="大胆说出你的答案吧..." 
          :disabled="isLoading"
        />
        <button class="send-btn" @click="send" :disabled="isLoading">
          {{ isLoading ? '思考中' : '发送' }}
        </button>
        <button class="finish-btn" @click="finish">结束</button>
      </div>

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
const isLoading = ref(false)
const API_BASE = 'http://127.0.0.1:8000'

onMounted(async () => {
  const job = route.query.job || 'java_backend'
  try {
    const res = await axios.post(`${API_BASE}/api/interview/start`, { job_type: job })
    sessionId.value = res.data.session_id
    messages.value.push({ role: 'ai', content: res.data.message })
  } catch (e) {
    alert("后端连接失败，请检查 uvicorn 是否启动！")
  }
})

const send = async () => {
  if (!inputText.value || isLoading.value) return
  messages.value.push({ role: 'user', content: inputText.value })
  const text = inputText.value
  inputText.value = ''
  isLoading.value = true
  
  try {
    const res = await axios.post(`${API_BASE}/api/interview/chat`, {
      session_id: sessionId.value,
      user_text: text
    })
    messages.value.push({ role: 'ai', content: res.data.reply })
  } catch(e) {
    messages.value.push({ role: 'ai', content: '网络开小差了，请再发一次。' })
  } finally {
    isLoading.value = false
  }
}

const finish = async () => {
  if (!sessionId.value) return
  isLoading.value = true
  try {
    const res = await axios.post(`${API_BASE}/api/interview/report?session_id=${sessionId.value}`)
    localStorage.setItem('interview_report', JSON.stringify(res.data.report))
    router.push('/report')
  } catch(e) {
    alert("生成报告失败，可能触发了限流，请稍后再试。")
  } finally {
    isLoading.value = false
  }
}

const exitInterview = () => {
  if (confirm("确定要退出当前面试吗？未完成的记录将不会生成评估报告。")) {
    router.push('/') 
  }
}
</script>

<style scoped>
/* 1. 外层深空背景 */
.page-wrapper {
  width: 100vw;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: radial-gradient(ellipse at bottom, #1B2735 0%, #090A0F 100%);
  margin: 0;
  padding: 0;
  overflow: hidden;
  position: relative;
}

/* ================= 星空特效 ================= */
.stars-container {
  position: absolute;
  top: 0; left: 0; width: 100%; height: 100%;
  overflow: hidden;
  z-index: 1;
  pointer-events: none; /* 让点击穿透星空层 */
}

.stars-container::before,
.stars-container::after {
  content: "";
  position: absolute;
  top: 0; left: 0; width: 200%; height: 200%;
  background-image: 
    radial-gradient(2px 2px at 20px 30px, #eee, rgba(0,0,0,0)),
    radial-gradient(2px 2px at 40px 70px, #fff, rgba(0,0,0,0)),
    radial-gradient(2px 2px at 50px 160px, #ddd, rgba(0,0,0,0)),
    radial-gradient(2px 2px at 90px 40px, #fff, rgba(0,0,0,0)),
    radial-gradient(2px 2px at 130px 80px, #fff, rgba(0,0,0,0)),
    radial-gradient(2px 2px at 160px 120px, #ddd, rgba(0,0,0,0));
  background-repeat: repeat;
  background-size: 200px 200px;
  animation: stars-animation 100s linear infinite;
  opacity: 0.8;
}
.stars-container::after {
  background-size: 300px 300px;
  animation: stars-animation 150s linear infinite;
  opacity: 0.5;
}

@keyframes stars-animation {
  0% { transform: translateY(0); }
  100% { transform: translateY(-50%); }
}

/* ================= 聊天卡片主体 (玻璃拟态) ================= */
.chat-card {
  position: relative;
  z-index: 2; /* 在星空之上 */
  width: 75vw;      
  height: 80vh;     
  max-width: 1000px;
  max-height: 850px;
  background: rgba(255, 255, 255, 0.05); /* 极暗的透明玻璃 */
  backdrop-filter: blur(15px);
  -webkit-backdrop-filter: blur(15px);
  border-radius: 24px;
  border: 1px solid rgba(0, 242, 254, 0.2); /* 青蓝色微光边框 */
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.6), 0 0 20px rgba(0, 242, 254, 0.1);
  display: flex;
  flex-direction: column;
  overflow: hidden; 
}

/* 顶部状态栏 */
.header {
  padding: 18px 25px;
  background: rgba(0, 0, 0, 0.3); /* 半透明黑底 */
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0; 
}
.header h2 {
  margin: 0;
  color: #00f2fe; /* 荧光青蓝 */
  font-size: 18px;
  text-shadow: 0 0 10px rgba(0, 242, 254, 0.4);
}
.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.status {
  display: flex;
  align-items: center;
  color: #a0aab5;
  font-size: 13px;
}
.status-dot {
  width: 8px;
  height: 8px;
  background-color: #00f2fe;
  border-radius: 50%;
  margin-right: 6px;
  box-shadow: 0 0 8px #00f2fe;
}

.exit-btn {
  background: transparent;
  color: #a0aab5;
  border: 1px solid rgba(255, 255, 255, 0.2);
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: none;
}
.exit-btn:hover {
  background: #ff0844;
  color: white;
  border-color: #ff0844;
  box-shadow: 0 0 10px rgba(255, 8, 68, 0.5);
}

/* 聊天区域 */
.chat-box {
  flex: 1; 
  padding: 20px;
  overflow-y: auto; 
  display: flex;
  flex-direction: column;
  gap: 15px;
  background: rgba(0, 0, 0, 0.1); /* 内部再暗一点点 */
}

.msg {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  max-width: 85%;
}
.ai { align-self: flex-start; }
.user { align-self: flex-end; flex-direction: row-reverse; }

/* 气泡科技风配色 */
.bubble {
  padding: 12px 18px;
  border-radius: 20px;
  font-size: 15px;
  line-height: 1.5;
  word-wrap: break-word; 
  backdrop-filter: blur(5px);
}

/* AI 气泡：暗底 + 蓝光 */
.ai .bubble {
  background: rgba(0, 242, 254, 0.1); 
  color: #e0e0e0;
  border: 1px solid rgba(0, 242, 254, 0.3);
  border-bottom-left-radius: 4px;
  box-shadow: inset 0 0 10px rgba(0, 242, 254, 0.1);
}

/* 用户气泡：暗底 + 粉红流光 */
.user .bubble {
  background: rgba(255, 8, 68, 0.15); 
  color: #ffffff;
  border: 1px solid rgba(255, 8, 68, 0.4);
  border-bottom-right-radius: 4px;
  box-shadow: inset 0 0 10px rgba(255, 8, 68, 0.1);
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 18px;
  background: rgba(255, 255, 255, 0.1);
  box-shadow: 0 4px 10px rgba(0,0,0,0.3);
  flex-shrink: 0; 
}

/* 底部输入区 */
.input-area {
  padding: 15px 20px;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  gap: 12px;
  align-items: center;
  flex-shrink: 0; 
  border-top: 1px solid rgba(255, 255, 255, 0.05);
}

.input-area input {
  flex: 1;
  padding: 12px 18px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 30px;
  font-size: 14px;
  color: #fff; /* 输入文字变白 */
  outline: none;
  background: rgba(255, 255, 255, 0.05); 
  transition: all 0.3s;
}
.input-area input::placeholder {
  color: #666;
}
.input-area input:focus {
  background: rgba(255, 255, 255, 0.1);
  border-color: #00f2fe;
  box-shadow: 0 0 10px rgba(0, 242, 254, 0.2);
}

/* 按钮发光特效 */
button {
  padding: 12px 20px;
  border: none;
  border-radius: 30px;
  font-size: 14px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #fff;
}
.send-btn { 
  background: linear-gradient(45deg, #00f2fe, #4facfe); 
}
.send-btn:hover:not(:disabled) { 
  box-shadow: 0 0 15px #00f2fe;
  transform: translateY(-2px); 
}
.finish-btn { 
  background: linear-gradient(45deg, #ff0844, #ffb199); 
}
.finish-btn:hover { 
  box-shadow: 0 0 15px #ff0844;
  transform: translateY(-2px); 
}
button:disabled { background: #333; color: #888; cursor: not-allowed; }
</style>