<template>
  <div :class="['page-wrapper', isDarkMode ? 'theme-dark' : 'theme-light', isStrict ? 'strict-mode' : '']">
    
    <!-- 1. 星空背景 (暗黑模式) -->
    <div class="stars-container" v-show="isDarkMode"></div>

    <!-- 2. 多巴胺背景 (明亮模式) -->
    <div class="light-bg" v-show="!isDarkMode">
      <div class="road-light"><div class="road-line-light"></div></div>
    </div>

    <!-- 3. 聊天卡片主体 -->
    <div class="chat-card">
      
      <!-- 顶部状态栏 -->
      <div class="header">
        <div class="header-left">
          <h2>🎤 {{ t.interviewTitle }}</h2>
          <div class="status">
            <span class="status-dot" :class="{ 'warning': timeLeft <= 60, 'strict-dot': isStrict }"></span>
            {{ isStrict ? t.strictInterviewer : t.interviewOnline }}
          </div>
        </div>
        
        <!-- 计时器 -->
        <div class="timer" :class="{ 'timer-warning': timeLeft <= 60 }">
          ⏱️ {{ formattedTime }}
        </div>

        <!-- 退出按钮 -->
        <button class="exit-btn" @click="exitInterview"> {{ t.exit }} </button>
      </div>

      <!-- 聊天区域 -->
      <div class="chat-box" ref="chatBoxRef">
        <div v-for="(msg, idx) in messages" :key="idx" :class="['msg', msg.role]">
          <div v-if="msg.role === 'ai'" class="avatar ai-avatar">{{ isStrict ? '😤' : '🤖' }}</div>
          <div class="bubble">{{ msg.content }}</div>
          <div v-if="msg.role === 'user'" class="avatar user-avatar">🙋‍♂️</div>
        </div>
        
        <!-- AI 正在思考的提示 -->
        <div v-if="isLoading" class="msg ai">
          <div class="avatar ai-avatar">{{ isStrict ? '😤' : '🤖' }}</div>
          <div class="bubble loading-bubble">{{ t.thinking }}</div>
        </div>
      </div>

      <!-- 底部输入区 -->
      <div class="input-area">
        <input 
          v-model="inputText" 
          @keyup.enter="send" 
          :placeholder="t.inputPlaceholder" 
          :disabled="isLoading || isFinished"
        />
        <button class="send-btn" @click="send" :disabled="isLoading || !inputText.trim() || isFinished">
          {{ isLoading ? '...' : t.send }}
        </button>
        <button class="finish-btn" @click="() => finish(false)"> {{ t.finish }} </button>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()

const job = route.query.job || 'java_backend'
const isEnglish = route.query.lang === 'en'
const isDarkMode = route.query.theme !== 'light'
const durationMins = parseInt(route.query.duration) || 10
// 新增：接收面试官风格
const isStrict = route.query.style === 'strict'

const messages = ref([])
const inputText = ref('')
const sessionId = ref('')
const isLoading = ref(false)
const isFinished = ref(false)
const chatBoxRef = ref(null)
const API_BASE = 'http://127.0.0.1:8000'

const timeLeft = ref(durationMins * 60)
let timerInterval = null

const formattedTime = computed(() => {
  const m = Math.floor(timeLeft.value / 60).toString().padStart(2, '0')
  const s = (timeLeft.value % 60).toString().padStart(2, '0')
  return `${m}:${s}`
})

const dict = {
  zh: {
    interviewTitle: 'AI 智能模拟面试',
    interviewOnline: '面试官在线',
    strictInterviewer: '严厉面试官在线（高压模式）',
    exit: '退出',
    send: '发送',
    finish: '结束',
    thinking: '正在思考...',
    inputPlaceholder: '大胆说出你的答案吧...',
    confirmExit: '确定要退出当前面试吗？未完成的记录将不会生成报告。',
    timeUp: '面试时间到！正在为你生成报告...',
    isGenerating: '正在生成报告，请稍候...',
    reportFail: '报告生成失败，可能触发了限流。'
  },
  en: {
    interviewTitle: 'AI Mock Interview',
    interviewOnline: 'Interviewer Online',
    strictInterviewer: 'Strict Interviewer Online',
    exit: 'Exit',
    send: 'Send',
    finish: 'Finish',
    thinking: 'Thinking...',
    inputPlaceholder: 'Type your answer here...',
    confirmExit: 'Are you sure you want to exit? The report will not be generated.',
    timeUp: 'Time is up! Generating your report...',
    isGenerating: 'Generating report, please wait...',
    reportFail: 'Failed to generate report. Please try again.'
  }
}
const t = computed(() => isEnglish ? dict.en : dict.zh)

const scrollToBottom = async () => {
  await nextTick()
  if (chatBoxRef.value) {
    chatBoxRef.value.scrollTop = chatBoxRef.value.scrollHeight
  }
}

onMounted(async () => {
  startTimer()
  try {
    // 新增：把 style 传给后端，决定大模型 Prompt 严厉还是正常
    const res = await axios.post(`${API_BASE}/api/interview/start`, { 
      job_type: job,
      style: isStrict ? 'strict' : 'normal'
    })
    sessionId.value = res.data.session_id
    messages.value.push({ role: 'ai', content: res.data.message })
    scrollToBottom()
  } catch (e) {
    alert("后端连接失败，请检查服务是否启动！")
  }
})

onUnmounted(() => {
  if (timerInterval) clearInterval(timerInterval)
})

const startTimer = () => {
  timerInterval = setInterval(() => {
    if (timeLeft.value > 0) {
      timeLeft.value--
      if (timeLeft.value === 0) {
        clearInterval(timerInterval)
        finish(true) 
      }
    }
  }, 1000)
}

const send = async () => {
  if (!inputText.value.trim() || isLoading.value || isFinished.value) return
  if (timeLeft.value <= 0) {
    finish(true)
    return
  }

  messages.value.push({ role: 'user', content: inputText.value })
  const text = inputText.value
  inputText.value = ''
  isLoading.value = true
  scrollToBottom()
  
  try {
    const res = await axios.post(`${API_BASE}/api/interview/chat`, {
      session_id: sessionId.value,
      user_text: text
    })
    messages.value.push({ role: 'ai', content: res.data.reply })
    scrollToBottom()
  } catch(e) {
    messages.value.push({ role: 'ai', content: '网络开小差了...' })
  } finally {
    isLoading.value = false
    if (timeLeft.value <= 0) {
      finish(true)
    }
  }
}

const finish = async (isTimeOut = false) => {
  if (isFinished.value) return
  isFinished.value = true
  
  if (isTimeOut) {
    messages.value.push({ role: 'ai', content: t.value.timeUp })
    scrollToBottom()
  } else {
    messages.value.push({ role: 'ai', content: t.value.isGenerating })
    scrollToBottom()
  }

  isLoading.value = true
  try {
    const user = JSON.parse(localStorage.getItem('current_user') || 'null')
    const userIdParam = user ? `&user_id=${user.id}` : ''
    
    const res = await axios.post(
      `${API_BASE}/api/interview/report?session_id=${sessionId.value}&job_type=${job}${userIdParam}`
    )
    localStorage.setItem('interview_report', JSON.stringify(res.data.report))
    setTimeout(() => {
      router.push({ 
        path: '/report', 
        query: { 
          theme: isDarkMode ? 'dark' : 'light', 
          lang: isEnglish ? 'en' : 'zh' 
        } 
      })
    }, 1500)
  } catch(e) {
    alert(t.value.reportFail)
    isFinished.value = false
  } finally {
    isLoading.value = false
  }
}

const exitInterview = () => {
  if (confirm(t.value.confirmExit)) {
    router.push('/')
  }
}
</script>

<style scoped>
.page-wrapper {
  width: 100vw; height: 100vh; display: flex; justify-content: center; align-items: center;
  margin: 0; padding: 0; overflow: hidden; position: relative; transition: background 0.8s ease;
}
.theme-dark { background: radial-gradient(ellipse at bottom, #1B2735 0%, #090A0F 100%); }
.theme-light { background: linear-gradient(135deg, #FFDEE9 0%, #B5FFFC 100%); }

/* 严厉模式背景微调：暗黑下泛红压迫感 */
.theme-dark.strict-mode {
  background: radial-gradient(ellipse at bottom, #2a1018 0%, #090A0F 100%);
}

.stars-container { position: absolute; top: 0; left: 0; width: 100vw; height: 100vh; overflow: hidden; z-index: 0; pointer-events: none; }
.stars-container::before, .stars-container::after { content: ""; position: absolute; top: 0; left: 0; width: 100vw; height: 200vh; background-image: radial-gradient(2px 2px at 20px 30px, #eee, rgba(0,0,0,0)), radial-gradient(2px 2px at 40px 70px, #fff, rgba(0,0,0,0)), radial-gradient(2px 2px at 50px 160px, #ddd, rgba(0,0,0,0)), radial-gradient(2px 2px at 90px 40px, #fff, rgba(0,0,0,0)), radial-gradient(2px 2px at 130px 80px, #fff, rgba(0,0,0,0)), radial-gradient(2px 2px at 160px 120px, #ddd, rgba(0,0,0,0)); background-repeat: repeat; background-size: 250px 250px; animation: stars-animation 120s linear infinite; opacity: 0.8; }
.stars-container::after { background-size: 400px 400px; animation: stars-animation 180s linear infinite; opacity: 0.5; }
@keyframes stars-animation { 0% { transform: translateY(0); } 100% { transform: translateY(-50%); } }

.light-bg { position: absolute; top: 0; left: 0; width: 100vw; height: 100vh; overflow: hidden; z-index: 0; }
.road-light { position: absolute; bottom: -20vh; right: -20vw; width: 150vw; height: 120px; background: rgba(255, 209, 102, 0.4); transform: rotate(-35deg); transform-origin: bottom right; }
.road-line-light { position: absolute; top: 50%; left: 0; width: 100%; height: 6px; background: repeating-linear-gradient(to right, rgba(255,255,255,0.6) 0, rgba(255,255,255,0.6) 30px, transparent 30px, transparent 60px); transform: translateY(-50%); }

.chat-card {
  position: relative; z-index: 2;
  width: 75vw; height: 85vh; max-width: 1000px; max-height: 900px;
  border-radius: 24px; display: flex; flex-direction: column; overflow: hidden; transition: all 0.5s ease;
}
.theme-dark .chat-card { background: rgba(255, 255, 255, 0.05); backdrop-filter: blur(15px); -webkit-backdrop-filter: blur(15px); border: 1px solid rgba(0, 242, 254, 0.2); box-shadow: 0 15px 50px rgba(0, 0, 0, 0.6), 0 0 20px rgba(0, 242, 254, 0.1); }
.theme-dark.strict-mode .chat-card { border-color: rgba(255, 8, 68, 0.45); box-shadow: 0 15px 50px rgba(0, 0, 0, 0.7), 0 0 25px rgba(255, 8, 68, 0.25); }

.theme-light .chat-card { background: rgba(255, 255, 255, 0.85); box-shadow: 0 15px 50px rgba(0, 0, 0, 0.1), 0 0 0 4px rgba(255, 209, 102, 0.3); }
.theme-light.strict-mode .chat-card { box-shadow: 0 15px 50px rgba(0, 0, 0, 0.1), 0 0 0 4px rgba(255, 77, 79, 0.5); }

.header { padding: 18px 25px; display: flex; justify-content: space-between; align-items: center; flex-shrink: 0; }
.theme-dark .header { background: rgba(0, 0, 0, 0.3); border-bottom: 1px solid rgba(255, 255, 255, 0.05); }
.theme-light .header { background: rgba(255, 255, 255, 0.5); border-bottom: 1px solid #f0f0f0; }

.header-left { display: flex; align-items: center; gap: 20px; }
.header h2 { margin: 0; font-size: 18px; }
.theme-dark .header h2 { color: #00f2fe; text-shadow: 0 0 10px rgba(0, 242, 254, 0.4); }
.theme-dark.strict-mode .header h2 { color: #ff4d6d; text-shadow: 0 0 10px rgba(255, 8, 68, 0.5); }
.theme-light .header h2 { color: #FF6B6B; }

.status { display: flex; align-items: center; font-size: 13px; }
.theme-dark .status { color: #a0aab5; }
.theme-light .status { color: #666; }
.status-dot { width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; }
.theme-dark .status-dot { background-color: #00f2fe; box-shadow: 0 0 8px #00f2fe; }
.theme-light .status-dot { background-color: #4ECDC4; box-shadow: 0 0 8px #4ECDC4; }
.status-dot.strict-dot { background-color: #ff0844 !important; box-shadow: 0 0 8px #ff0844 !important; }

.timer { font-size: 18px; font-weight: bold; font-family: monospace; padding: 5px 15px; border-radius: 20px; transition: all 0.3s; }
.theme-dark .timer { background: rgba(0, 242, 254, 0.1); color: #00f2fe; border: 1px solid rgba(0, 242, 254, 0.3); }
.theme-light .timer { background: #FFF5B8; color: #d68a00; border: 1px solid #FFD166; }

.timer-warning { animation: blink 1s infinite alternate; }
@keyframes blink { 0% { opacity: 0.5; } 100% { opacity: 1; } }
.theme-dark .timer-warning { background: rgba(255, 8, 68, 0.2); color: #ff0844; border-color: #ff0844; }
.theme-light .timer-warning { background: #ffebeb; color: #ff4d4f; border-color: #ff4d4f; }

.exit-btn { padding: 6px 14px; border-radius: 20px; font-size: 13px; cursor: pointer; transition: all 0.3s; }
.theme-dark .exit-btn { background: transparent; color: #a0aab5; border: 1px solid rgba(255, 255, 255, 0.2); }
.theme-dark .exit-btn:hover { background: #ff0844; color: white; border-color: #ff0844; }
.theme-light .exit-btn { background: #f4f7f6; color: #666; border: none; }
.theme-light .exit-btn:hover { background: #ff4d4f; color: white; }

.chat-box { flex: 1; padding: 20px; overflow-y: auto; display: flex; flex-direction: column; gap: 15px; }
.theme-dark .chat-box { background: rgba(0, 0, 0, 0.1); }
.theme-light .chat-box { background: #fafafa; }

.msg { display: flex; align-items: flex-end; gap: 10px; max-width: 85%; }
.ai { align-self: flex-start; }
.user { align-self: flex-end; }

.bubble { padding: 12px 18px; border-radius: 20px; font-size: 15px; line-height: 1.5; word-wrap: break-word; }
.theme-dark .bubble { backdrop-filter: blur(5px); }
.theme-light .bubble { box-shadow: 0 4px 10px rgba(0,0,0,0.04); }

.theme-dark .ai .bubble { background: rgba(0, 242, 254, 0.1); color: #e0e0e0; border: 1px solid rgba(0, 242, 254, 0.3); border-bottom-left-radius: 4px; }
.theme-dark.strict-mode .ai .bubble { background: rgba(255, 8, 68, 0.12); color: #ffe0e6; border-color: rgba(255, 8, 68, 0.45); }
.theme-light .ai .bubble { background: #FFF5B8; color: #333; border-bottom-left-radius: 4px; border: 1px solid #FFD166; }
.theme-light.strict-mode .ai .bubble { background: #ffe4e6; border-color: #ff4d4f; }

.theme-dark .user .bubble { background: rgba(255, 8, 68, 0.15); color: #ffffff; border: 1px solid rgba(255, 8, 68, 0.4); border-bottom-right-radius: 4px; }
.theme-light .user .bubble { background: #A8E6CF; color: #2D3436; border-bottom-right-radius: 4px; border: 1px solid #4ECDC4; }

.avatar { width: 36px; height: 36px; border-radius: 50%; display: flex; justify-content: center; align-items: center; font-size: 18px; flex-shrink: 0; }
.theme-dark .avatar { background: rgba(255, 255, 255, 0.1); box-shadow: 0 4px 10px rgba(0,0,0,0.3); }
.theme-light .avatar { background: white; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }

.loading-bubble { font-style: italic; opacity: 0.7; animation: blink 1s infinite alternate; }

.input-area { padding: 15px 20px; display: flex; gap: 12px; align-items: center; flex-shrink: 0; }
.theme-dark .input-area { background: rgba(0, 0, 0, 0.4); border-top: 1px solid rgba(255, 255, 255, 0.05); }
.theme-light .input-area { background: white; border-top: 1px solid #f0f0f0; }

.input-area input { flex: 1; padding: 12px 18px; border-radius: 30px; font-size: 14px; outline: none; transition: all 0.3s; }
.theme-dark .input-area input { background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255, 255, 255, 0.1); color: #fff; }
.theme-dark .input-area input:focus { border-color: #00f2fe; box-shadow: 0 0 10px rgba(0, 242, 254, 0.2); }
.theme-dark.strict-mode .input-area input:focus { border-color: #ff0844; box-shadow: 0 0 10px rgba(255, 8, 68, 0.3); }
.theme-light .input-area input { background: #f4f7f6; border: 1px solid transparent; color: #333; }
.theme-light .input-area input:focus { background: white; border-color: #FFD166; box-shadow: 0 0 10px rgba(255, 209, 102, 0.2); }

.send-btn, .finish-btn { padding: 12px 20px; border: none; border-radius: 30px; font-size: 14px; font-weight: bold; cursor: pointer; transition: all 0.3s; color: #fff; }
.theme-dark .send-btn { background: linear-gradient(45deg, #00f2fe, #4facfe); }
.theme-dark .finish-btn { background: linear-gradient(45deg, #ff0844, #ffb199); }
.theme-light .send-btn { background: #4ECDC4; }
.theme-light .finish-btn { background: #FF6B6B; }

.send-btn:hover:not(:disabled), .finish-btn:hover:not(:disabled) { transform: translateY(-2px); }
.theme-dark .send-btn:hover:not(:disabled) { box-shadow: 0 0 15px #00f2fe; }
.theme-dark .finish-btn:hover:not(:disabled) { box-shadow: 0 0 15px #ff0844; }
.theme-light .send-btn:hover:not(:disabled) { box-shadow: 0 4px 15px rgba(78, 205, 196, 0.4); }
.theme-light .finish-btn:hover:not(:disabled) { box-shadow: 0 4px 15px rgba(255, 107, 107, 0.4); }
button:disabled { opacity: 0.5; cursor: not-allowed; transform: none !important; box-shadow: none !important; }
</style>