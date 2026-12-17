<template>
  <div :class="['page-wrapper', isDarkMode ? 'theme-dark' : 'theme-light', isStrict ? 'strict-mode' : '']">
    <div class="stars-container" v-show="isDarkMode"></div>
    <div class="light-bg" v-show="!isDarkMode">
      <div class="road-light"><div class="road-line-light"></div></div>
    </div>

    <div class="chat-card">
      <div class="header">
        <div class="header-left">
          <h2>🎤 {{ t.interviewTitle }}</h2>
          <div class="status">
            <span class="status-dot" :class="{ 'warning': isFullMock && timeLeft <= 60, 'strict-dot': isStrict }"></span>
            {{ isStrict ? t.strictInterviewer : t.interviewOnline }}
          </div>
        </div>

        <div class="header-right">
          <button v-if="ttsSupported" class="icon-btn" :class="{ on: voicesOn }" :title="t.voiceSwitch" @click="toggleVoice">
            {{ voicesOn ? '🔊' : '🔇' }}
          </button>
          <button class="icon-btn" :title="t.history" @click="showSidebar = !showSidebar">📚</button>
          <button class="icon-btn" :title="t.newChat" @click="startNewConversation">➕</button>

          <div v-if="isFullMock" class="timer" :class="{ 'timer-warning': timeLeft <= 60 }">
            <span class="timer-ico">⏱️</span><span>{{ formattedTime }}</span>
          </div>
          <div v-else class="timer infinite-tag">♾️ {{ t.infiniteTag }}</div>

          <button class="exit-btn" @click="exitInterview">{{ t.exit }}</button>
        </div>
      </div>

      <div class="chat-box" ref="chatBoxRef" @scroll="onChatScroll">
        <div v-for="(msg, idx) in messages" :key="idx" :class="['msg', msg.role]">
          <div v-if="msg.role === 'ai'" class="avatar ai-avatar">{{ isStrict ? '😤' : '🤖' }}</div>
          /* 我改了一下 */
          <div class="bubble" v-html="formatText(msg.content)"></div>
          <button
            v-if="msg.role === 'ai' && ttsSupported"
            class="replay-btn"
            :class="{ active: speaking && speakingText === msg.content }"
            :title="speaking && speakingText === msg.content ? t.stop : t.replay"
            @click="onReplay(msg.content)"
          >{{ speaking && speakingText === msg.content ? '⏹' : '🔊' }}</button>
          <div v-if="msg.role === 'user'" class="avatar user-avatar">🙋‍♂️</div>
        </div>

        <div v-if="isLoading" class="msg ai">
          <div class="avatar ai-avatar">{{ isStrict ? '😤' : '🤖' }}</div>
          <div class="bubble loading-bubble">{{ t.thinking }}</div>
        </div>
      </div>

      <div class="float-btns">
        <button v-show="showTopBtn" class="float-btn" :title="t.backToTop" @click="scrollToTop">⬆️</button>
        <button v-show="showBottomBtn" class="float-btn" :title="t.backToBottom" @click="scrollToBottom">⬇️</button>
      </div>

      
      <div class="input-area">
        <textarea
          ref="inputRef"
          v-model="inputText"
          rows="1"
          @input="autoResize"
          @keydown="onInputKeydown"
          :placeholder="t.inputPlaceholder"
          :disabled="isLoading || isFinished || timeExpired"
        ></textarea>

        <button v-if="recognitionSupported" class="mic-btn" :class="{ active: recording }" :title="t.mic" @click="toggleRecognition">🎤</button>
        <button class="send-btn" @click="send" :disabled="isLoading || !inputText.trim() || isFinished || timeExpired">
          {{ isLoading ? '...' : t.send }}
        </button>
        <button class="finish-btn" @click="() => finish(false)">{{ t.finish }}</button>
      </div>
    </div>

    <div class="sidebar-mask" v-if="showSidebar" @click="showSidebar = false"></div>
    <aside class="sidebar" :class="{ open: showSidebar }">
      <div class="sidebar-head">
        <h3>📚 {{ t.history }}</h3>
        <button class="close-btn" @click="showSidebar = false">✕</button>
      </div>
      <button class="new-chat-btn" @click="startNewConversation">➕ {{ t.newChat }}</button>
      <div class="history-list">
        <div v-if="!historyList.length" class="empty-history">{{ t.emptyHistory }}</div>
        <div v-for="item in historyList" :key="item.sessionId" class="history-item">
          <div class="history-main" @click="loadConversation(item)">
            <div class="history-title">{{ item.title }}</div>
            <div class="history-time">{{ formatTime(item.createdAt) }}</div>
          </div>
          <button class="del-btn" :title="t.delete" @click="deleteConversation(item.sessionId)">🗑</button>
        </div>
      </div>
    </aside>
  </div>
</template>


<script setup>
import { ref, onMounted, onUnmounted, computed, nextTick, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()

const job = route.query.job || 'java_backend'
const isEnglish = route.query.lang === 'en'
const isDarkMode = route.query.theme !== 'light'
const mode = route.query.mode || 'infinite'
const isFullMock = mode === 'full_mock'
const isStrict = route.query.style === 'strict'

const selectedResume = ref(null)
try {
  selectedResume.value = JSON.parse(localStorage.getItem('interview_selected_resume') || 'null')
} catch {
  selectedResume.value = null
}

const messages = ref([])
const inputText = ref('')
const sessionId = ref('')
const isLoading = ref(false)
const isFinished = ref(false)
const timeExpired = ref(false)
const chatBoxRef = ref(null)
const API_BASE = ''


const inputRef = ref(null)
const MAX_INPUT_HEIGHT = 140

const timeLeft = ref(0)
let timerInterval = null

const voicesOn = ref(true)
const recording = ref(false)
const historyList = ref([])
const deletedSessions = ref(new Set())
const showSidebar = ref(false)
const showTopBtn = ref(false)
const showBottomBtn = ref(false)
const speaking = ref(false)
const speakingText = ref('')

const RecognitionCtor = window.SpeechRecognition || window.webkitSpeechRecognition
const recognitionSupported = !!RecognitionCtor
const ttsSupported = 'speechSynthesis' in window

let recognition = null
let typeTimer = null
const HISTORY_KEY = 'interview_history_v2'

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
    infiniteTag: '无限模式',
    exit: '退出',
    send: '发送',
    finish: '结束',
    thinking: '正在思考...',
    inputPlaceholder: '大胆说出你的答案吧...',
    confirmExit: '确定要退出当前面试吗？未完成的记录将不会生成报告。',
    timeUp: '面试时间到！正在为你生成报告...',
    isGenerating: '正在生成报告，请稍候...',
    reportFail: '报告生成失败，可能触发了限流。',
    voiceSwitch: 'AI 语音播报开关',
    history: '历史会话',
    newChat: '新建对话',
    mic: '语音输入',
    replay: '重新朗读',
    stop: '停止朗读',
    backToTop: '回到顶部',
    backToBottom: '回到底部',
    emptyHistory: '暂无历史对话',
    delete: '删除该会话'
  },
  en: {
    interviewTitle: 'AI Mock Interview',
    interviewOnline: 'Interviewer Online',
    strictInterviewer: 'Strict Interviewer Online',
    infiniteTag: 'Infinite',
    exit: 'Exit',
    send: 'Send',
    finish: 'Finish',
    thinking: 'Thinking...',
    inputPlaceholder: 'Type your answer here...',
    confirmExit: 'Are you sure you want to exit? The report will not be generated.',
    timeUp: 'Time is up! Generating your report...',
    isGenerating: 'Generating report, please wait...',
    reportFail: 'Failed to generate report. Please try again.',
    voiceSwitch: 'Toggle AI voice',
    history: 'History',
    newChat: 'New chat',
    mic: 'Voice input',
    replay: 'Replay',
    stop: 'Stop speaking',
    backToTop: 'Back to top',
    backToBottom: 'Scroll to bottom',
    emptyHistory: 'No history yet',
    delete: 'Delete this chat'
  }
}
const t = computed(() => (isEnglish ? dict.en : dict.zh))


const escapeHtml = (s) =>
  String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
const formatText = (text) => {
  if (!text) return ''
  return escapeHtml(text)
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br>')
}


const autoResize = () => {
  const el = inputRef.value
  if (!el) return
  el.style.height = 'auto'
  el.style.height = Math.min(el.scrollHeight, MAX_INPUT_HEIGHT) + 'px'
  el.style.overflowY = el.scrollHeight > MAX_INPUT_HEIGHT ? 'auto' : 'hidden'
}
const onInputKeydown = (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    if (e.isComposing || e.keyCode === 229) return
    e.preventDefault()
    send()
  }
}


watch(inputText, () => nextTick(autoResize))

const scrollToBottom = async () => {
  await nextTick()
  if (chatBoxRef.value) chatBoxRef.value.scrollTop = chatBoxRef.value.scrollHeight
}
const scrollToTop = () => { if (chatBoxRef.value) chatBoxRef.value.scrollTop = 0 }
const onChatScroll = () => {
  const el = chatBoxRef.value
  if (!el) return
  showTopBtn.value = el.scrollTop > 200
  showBottomBtn.value = el.scrollHeight - el.scrollTop - el.clientHeight > 200
}

let cachedVoices = []
const refreshVoices = () => { if (ttsSupported) cachedVoices = window.speechSynthesis.getVoices() }
if (ttsSupported) {
  refreshVoices()
  window.speechSynthesis.onvoiceschanged = refreshVoices
}
const pickVoice = () => {
  const list = cachedVoices
  if (!list.length) return null
  const matched = list.filter(v => isEnglish ? /^en/i.test(v.lang) : /^zh/i.test(v.lang))
  const pool = matched.length ? matched : list
  const score = (v) => {
    let s = 0
    const n = (v.name || '').toLowerCase()
    if (/yaoyao/.test(n)) s += 30
    else if (/female|woman|huihui|xiaoxiao|xiaoxuan|xiaoyi|tingting|xiaomei|xiaohan|xiaomo|yunxia|xiaochen|xiaomeng/.test(n)) s += 10
    return s
  }
  return pool.slice().sort((a, b) => score(b) - score(a))[0]
}
const speak = (text) => {
  if (!ttsSupported || !text) return
  window.speechSynthesis.cancel()
  const utter = new SpeechSynthesisUtterance(text)
  utter.lang = isEnglish ? 'en-US' : 'zh-CN'
  utter.rate = 1.05
  const voice = pickVoice()
  if (voice) utter.voice = voice
  const onDone = () => { speaking.value = false; speakingText.value = '' }
  utter.onend = onDone
  utter.onerror = onDone
  window.speechSynthesis.speak(utter)
  speaking.value = true
  speakingText.value = text
}
const stopSpeak = () => {
  if (ttsSupported) window.speechSynthesis.cancel()
  speaking.value = false
  speakingText.value = ''
}
const onReplay = (text) => {
  if (speaking.value && speakingText.value === text) { stopSpeak(); return }
  speak(text)
}
const toggleVoice = () => { voicesOn.value = !voicesOn.value; if (!voicesOn.value) stopSpeak() }

const toggleRecognition = () => {
  if (!recognitionSupported) return
  if (recording.value) { recognition && recognition.stop(); return }
  recognition = new RecognitionCtor()
  recognition.lang = isEnglish ? 'en-US' : 'zh-CN'
  recognition.continuous = false
  recognition.interimResults = false
  recognition.onresult = (event) => {
    const spoken = event.results[0][0].transcript
    inputText.value = inputText.value.trim() ? `${inputText.value.trim()} ${spoken}` : spoken
  }
  recognition.onend = () => { recording.value = false }
  recognition.onerror = () => { recording.value = false }
  recognition.start()
  recording.value = true
}

const typewrite = (fullText, msgIndex) => {
  return new Promise((resolve) => {
    let i = 0
    messages.value[msgIndex].content = ''
    if (typeTimer) clearInterval(typeTimer)
    const total = (fullText || '').length
    const step = Math.max(1, Math.ceil(total / 35))
    typeTimer = setInterval(() => {
      i += step
      messages.value[msgIndex].content = fullText.slice(0, i)
      scrollToBottom()
      if (i >= total) {
        clearInterval(typeTimer)
        typeTimer = null
        messages.value[msgIndex].content = fullText
        resolve()
      }
    }, 20)
  })
}

const loadHistory = () => {
  try { historyList.value = JSON.parse(localStorage.getItem(HISTORY_KEY) || '[]') } catch { historyList.value = [] }
}
const persistHistory = () => localStorage.setItem(HISTORY_KEY, JSON.stringify(historyList.value))
const saveCurrentToHistory = () => {
  const hasUser = messages.value.some(m => m.role === 'user')
  if (!hasUser || !sessionId.value || deletedSessions.value.has(sessionId.value)) return
  const firstUser = messages.value.find(m => m.role === 'user')
  const title = firstUser ? firstUser.content.slice(0, 20) : t.value.interviewTitle
  const existing = historyList.value.find(h => h.sessionId === sessionId.value)
  if (existing) {
    existing.messages = messages.value.map(m => ({ ...m }))
    existing.updatedAt = Date.now()
  } else {
    historyList.value.unshift({
      sessionId: sessionId.value,
      title,
      messages: messages.value.map(m => ({ ...m })),
      createdAt: Date.now()
    })
  }
  persistHistory()
}
const formatTime = (ts) => {
  if (!ts) return ''
  const d = new Date(ts)
  const hh = String(d.getHours()).padStart(2, '0')
  const mm = String(d.getMinutes()).padStart(2, '0')
  return `${d.getMonth() + 1}/${d.getDate()} ${hh}:${mm}`
}
const loadConversation = (item) => {
  saveCurrentToHistory()
  messages.value = item.messages.map(m => ({ ...m }))
  sessionId.value = item.sessionId
  showSidebar.value = false
  scrollToBottom()
}
const deleteConversation = (sid) => {
  historyList.value = historyList.value.filter(h => h.sessionId !== sid)
  deletedSessions.value.add(sid)
  persistHistory()
  if (sid === sessionId.value) {
    messages.value = []
    inputText.value = ''
    sessionId.value = ''
    isFinished.value = false
    stopSpeak()
    initInterview().catch(() => alert('后端连接失败，请检查服务是否启动！'))
  }
}

const initInterview = async () => {
  const res = await axios.post(`${API_BASE}/api/interview/start`, {
    job_type: job,
    style: isStrict ? 'strict' : 'normal',
    lang: isEnglish ? 'en' : 'zh',
    mode,
    resume_id: selectedResume.value?.id || '',
    resume_text: selectedResume.value?.text || ''
  })
  sessionId.value = res.data.session_id
  messages.value.push({ role: 'ai', content: res.data.message })
  scrollToBottom()

  if (isFullMock && res.data.duration_minutes) {
    timeLeft.value = res.data.duration_minutes * 60
    startTimer()
  } else {
    timeLeft.value = 0
  }
}

const startNewConversation = async () => {
  saveCurrentToHistory()
  messages.value = []
  inputText.value = ''
  sessionId.value = ''
  isFinished.value = false
  timeExpired.value = false
  stopSpeak()
  try { await initInterview() } catch { alert('后端连接失败，请检查服务是否启动！') }
}

onMounted(async () => {
  loadHistory()
 /* 我改了一下 */
  nextTick(autoResize)
  try {
    await initInterview()
    if (voicesOn.value) speak(messages.value[0]?.content)
  } catch {
    alert('后端连接失败，请检查服务是否启动！')
  }
})

onUnmounted(() => {
  if (timerInterval) clearInterval(timerInterval)
  if (typeTimer) clearInterval(typeTimer)
  if (recognition) recognition.stop()
  stopSpeak()
})

const startTimer = () => {
  if (timerInterval) clearInterval(timerInterval)
  timerInterval = setInterval(() => {
    if (timeLeft.value > 0) {
      timeLeft.value--
      if (timeLeft.value === 0) {
        clearInterval(timerInterval)
        timeExpired.value = true
        // 如果当前没有在等待 AI/打字，则直接结束；否则等本轮 send 完成后再结束
        if (!isLoading.value && !isFinished.value) {
          finish(true)
        }
      }
    }
  }, 1000)
}

const send = async () => {
  if (!inputText.value.trim() || isLoading.value || isFinished.value) return
  if (isFullMock && timeLeft.value <= 0) {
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
    const reply = res.data.reply
    const serverFinished = !!res.data.is_finished

    messages.value.push({ role: 'ai', content: '' })
    const aiIdx = messages.value.length - 1
    await typewrite(reply, aiIdx)
    saveCurrentToHistory()
    if (voicesOn.value) speak(reply)

    if (serverFinished) {
      // 后端判定题目/时间到达，考生已回答完，面试官不再提问，直接结束
      await finish(true, true)
      return
    }
  } catch {
    messages.value.push({ role: 'ai', content: '网络开小差了...' })
  } finally {
    isLoading.value = false
  }

  if (isFullMock && timeExpired.value && !isFinished.value) {
    finish(true)
  }
}

const finish = async (isTimeOut = false, skipEndingMsg = false) => {
  if (isFinished.value) return
  isFinished.value = true
  saveCurrentToHistory()
  stopSpeak()

  if (!skipEndingMsg) {
    const ending = isTimeOut ? t.value.timeUp : t.value.isGenerating
    messages.value.push({ role: 'ai', content: ending })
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
        query: { theme: isDarkMode ? 'dark' : 'light', lang: isEnglish ? 'en' : 'zh' }
      })
    }, 1000)
  } catch {
    alert(t.value.reportFail)
    isFinished.value = false
  } finally {
    isLoading.value = false
  }
}

const exitInterview = () => {
  if (confirm(t.value.confirmExit)) {
    saveCurrentToHistory()
    router.push({
      path: '/',
      query: { theme: isDarkMode ? 'dark' : 'light', lang: isEnglish ? 'en' : 'zh' }
    })
  }
}
</script>

<style scoped>
.page-wrapper { width: 100vw; height: 100vh; display: flex; justify-content: center; align-items: center; margin: 0; padding: 0; overflow: hidden; position: relative; transition: background 0.8s ease; }
.theme-dark { background: radial-gradient(ellipse at bottom, #1B2735 0%, #090A0F 100%); }
.theme-light { background: linear-gradient(135deg, #FFDEE9 0%, #B5FFFC 100%); }
.theme-dark.strict-mode { background: radial-gradient(ellipse at bottom, #2a1018 0%, #090A0F 100%); }

.stars-container { position: absolute; top: 0; left: 0; width: 100vw; height: 100vh; overflow: hidden; z-index: 0; pointer-events: none; }
.stars-container::before, .stars-container::after { content: ""; position: absolute; top: 0; left: 0; width: 100vw; height: 200vh; background-image: radial-gradient(2px 2px at 20px 30px, #eee, rgba(0,0,0,0)), radial-gradient(2px 2px at 40px 70px, #fff, rgba(0,0,0,0)), radial-gradient(2px 2px at 50px 160px, #ddd, rgba(0,0,0,0)), radial-gradient(2px 2px at 90px 40px, #fff, rgba(0,0,0,0)), radial-gradient(2px 2px at 130px 80px, #fff, rgba(0,0,0,0)), radial-gradient(2px 2px at 160px 120px, #ddd, rgba(0,0,0,0)); background-repeat: repeat; background-size: 250px 250px; animation: stars-animation 120s linear infinite; opacity: 0.8; }
.stars-container::after { background-size: 400px 400px; animation: stars-animation 180s linear infinite; opacity: 0.5; }
@keyframes stars-animation { 0% { transform: translateY(0); } 100% { transform: translateY(-50%); } }

.light-bg { position: absolute; top: 0; left: 0; width: 100vw; height: 100vh; overflow: hidden; z-index: 0; }
.road-light { position: absolute; bottom: -20vh; right: -20vw; width: 150vw; height: 120px; background: rgba(255, 209, 102, 0.4); transform: rotate(-35deg); transform-origin: bottom right; }
.road-line-light { position: absolute; top: 50%; left: 0; width: 100%; height: 6px; background: repeating-linear-gradient(to right, rgba(255,255,255,0.6) 0, rgba(255,255,255,0.6) 30px, transparent 30px, transparent 60px); transform: translateY(-50%); }

.chat-card { position: relative; z-index: 2; width: 75vw; height: 85vh; max-width: 1000px; max-height: 900px; border-radius: 24px; display: flex; flex-direction: column; overflow: hidden; transition: all 0.5s ease; }
.theme-dark .chat-card { background: rgba(255, 255, 255, 0.05); backdrop-filter: blur(15px); -webkit-backdrop-filter: blur(15px); border: 1px solid rgba(0, 242, 254, 0.2); box-shadow: 0 15px 50px rgba(0, 0, 0, 0.6), 0 0 20px rgba(0, 242, 254, 0.1); }
.theme-dark.strict-mode .chat-card { border-color: rgba(255, 8, 68, 0.45); box-shadow: 0 15px 50px rgba(0, 0, 0, 0.7), 0 0 25px rgba(255, 8, 68, 0.25); }
.theme-light .chat-card { background: rgba(255, 255, 255, 0.85); box-shadow: 0 15px 50px rgba(0, 0, 0, 0.1), 0 0 0 4px rgba(255, 209, 102, 0.3); }
.theme-light.strict-mode .chat-card { box-shadow: 0 15px 50px rgba(0, 0, 0, 0.1), 0 0 0 4px rgba(255, 77, 79, 0.5); }

.header { padding: 18px 25px; display: flex; justify-content: space-between; align-items: center; flex-shrink: 0; }
.theme-dark .header { background: rgba(0, 0, 0, 0.3); border-bottom: 1px solid rgba(255, 255, 255, 0.05); }
.theme-light .header { background: rgba(255, 255, 255, 0.5); border-bottom: 1px solid #f0f0f0; }
.header-left { display: flex; align-items: center; gap: 20px; }
.header-right { display: flex; align-items: center; gap: 10px; }
.header h2 { margin: 0; font-size: 18px; }
.theme-dark .header h2 { color: #00f2fe; text-shadow: 0 0 10px rgba(0, 242, 254, 0.4); }
.theme-dark.strict-mode .header h2 { color: #ff4d6d; text-shadow: 0 0 10px rgba(255, 8, 68, 0.5); }
.theme-light .header h2 { color: #FF6B6B; }

.status { display: flex; align-items: center; font-size: 13px; }
.theme-dark .status { color: #a0aab5; } .theme-light .status { color: #666; }
.status-dot { width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; }
.theme-dark .status-dot { background-color: #00f2fe; box-shadow: 0 0 8px #00f2fe; }
.theme-light .status-dot { background-color: #4ECDC4; box-shadow: 0 0 8px #4ECDC4; }
.status-dot.strict-dot, .status-dot.warning { background-color: #ff0844 !important; box-shadow: 0 0 8px #ff0844 !important; }

.timer { font-size: 18px; font-weight: bold; font-family: monospace; padding: 5px 15px; border-radius: 20px; transition: all 0.3s; display: flex; align-items: center; gap: 6px; }
.timer-ico { font-family: initial; }
.theme-dark .timer { background: rgba(0, 242, 254, 0.1); color: #00f2fe; border: 1px solid rgba(0, 242, 254, 0.3); }
.theme-light .timer { background: #FFF5B8; color: #d68a00; border: 1px solid #FFD166; }
.infinite-tag { font-family: inherit; font-size: 14px; }
.timer-warning { animation: blink 1s infinite alternate; }
@keyframes blink { 0% { opacity: 0.5; } 100% { opacity: 1; } }
.theme-dark .timer-warning { background: rgba(255, 8, 68, 0.2); color: #ff0844; border-color: #ff0844; }
.theme-light .timer-warning { background: #ffebeb; color: #ff4d4f; border-color: #ff4d4f; }

.exit-btn { padding: 6px 14px; border-radius: 20px; font-size: 13px; cursor: pointer; transition: all 0.3s; }
.theme-dark .exit-btn { background: transparent; color: #a0aab5; border: 1px solid rgba(255, 255, 255, 0.2); }
.theme-dark .exit-btn:hover { background: #ff0844; color: white; border-color: #ff0844; }
.theme-light .exit-btn { background: #f4f7f6; color: #666; border: none; }
.theme-light .exit-btn:hover { background: #ff4d4f; color: white; }

.icon-btn { width: 34px; height: 34px; border-radius: 50%; font-size: 15px; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: all 0.3s; }
.theme-dark .icon-btn { background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.15); color: #cfd6dd; }
.theme-dark .icon-btn:hover { border-color: #00f2fe; color: #00f2fe; }
.theme-light .icon-btn { background: #f4f7f6; border: 1px solid #eee; color: #666; }
.theme-light .icon-btn:hover { border-color: #4ECDC4; color: #4ECDC4; }
.icon-btn.on { box-shadow: 0 0 10px rgba(0,242,254,0.4); }

.chat-box { flex: 1; padding: 20px; overflow-y: auto; display: flex; flex-direction: column; gap: 15px; }
.theme-dark .chat-box { background: rgba(0, 0, 0, 0.1); } .theme-light .chat-box { background: #fafafa; }
.msg { display: flex; align-items: flex-end; gap: 10px; max-width: 85%; }
.ai { align-self: flex-start; } .user { align-self: flex-end; }
.bubble { padding: 12px 18px; border-radius: 20px; font-size: 15px; line-height: 1.5; word-wrap: break-word; }
.theme-dark .bubble { backdrop-filter: blur(5px); } .theme-light .bubble { box-shadow: 0 4px 10px rgba(0,0,0,0.04); }
.theme-dark .ai .bubble { background: rgba(0, 242, 254, 0.1); color: #e0e0e0; border: 1px solid rgba(0, 242, 254, 0.3); border-bottom-left-radius: 4px; }
.theme-dark.strict-mode .ai .bubble { background: rgba(255, 8, 68, 0.12); color: #ffe0e6; border-color: rgba(255, 8, 68, 0.45); }
.theme-light .ai .bubble { background: #FFF5B8; color: #333; border-bottom-left-radius: 4px; border: 1px solid #FFD166; }
.theme-light.strict-mode .ai .bubble { background: #ffe4e6; border-color: #ff4d4f; }
.theme-dark .user .bubble { background: rgba(255, 8, 68, 0.15); color: #ffffff; border: 1px solid rgba(255, 8, 68, 0.4); border-bottom-right-radius: 4px; }
.theme-light .user .bubble { background: #A8E6CF; color: #2D3436; border-bottom-right-radius: 4px; border: 1px solid #4ECDC4; }

.avatar { width: 36px; height: 36px; border-radius: 50%; display: flex; justify-content: center; align-items: center; font-size: 18px; flex-shrink: 0; }
.theme-dark .avatar { background: rgba(255, 255, 255, 0.1); box-shadow: 0 4px 10px rgba(0,0,0,0.3); }
.theme-light .avatar { background: white; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }

.replay-btn { align-self: center; background: transparent; border: none; cursor: pointer; font-size: 15px; opacity: 0.7; padding: 2px; }
.replay-btn.active { opacity: 1; color: #ff4d6d; animation: blink 1s infinite alternate; }
.loading-bubble { font-style: italic; opacity: 0.7; animation: blink 1s infinite alternate; }

.float-btns { position: absolute; right: 18px; top: 50%; transform: translateY(-50%); display: flex; flex-direction: column; gap: 10px; z-index: 5; }
.float-btn { width: 36px; height: 36px; border-radius: 50%; cursor: pointer; font-size: 15px; display: flex; align-items: center; justify-content: center; border: 1px solid rgba(255,255,255,0.2); }
.theme-dark .float-btn { background: rgba(0,0,0,0.4); color: #cfd6dd; }
.theme-light .float-btn { background: white; color: #666; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }


.input-area { padding: 15px 20px; display: flex; gap: 12px; align-items: flex-end; flex-shrink: 0; }
.theme-dark .input-area { background: rgba(0, 0, 0, 0.4); border-top: 1px solid rgba(255, 255, 255, 0.05); }
.theme-light .input-area { background: white; border-top: 1px solid #f0f0f0; }


.input-area textarea {
  flex: 1;
  padding: 12px 18px;
  border-radius: 20px;
  font-size: 14px;
  line-height: 1.5;
  font-family: inherit;
  outline: none;
  resize: none;
  box-sizing: border-box;
  min-height: 44px;
  max-height: 140px;
  overflow-y: hidden;
  white-space: pre-wrap;
  word-break: break-word;
}
.theme-dark .input-area textarea { background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255, 255, 255, 0.1); color: #fff; }
.theme-dark .input-area textarea:focus { border-color: #00f2fe; box-shadow: 0 0 10px rgba(0, 242, 254, 0.2); }
.theme-dark.strict-mode .input-area textarea:focus { border-color: #ff0844; box-shadow: 0 0 10px rgba(255, 8, 68, 0.3); }
.theme-light .input-area textarea { background: #f4f7f6; border: 1px solid transparent; color: #333; }
.theme-light .input-area textarea:focus { background: white; border-color: #FFD166; box-shadow: 0 0 10px rgba(255, 209, 102, 0.2); }

.send-btn, .finish-btn { padding: 12px 20px; border: none; border-radius: 30px; font-size: 14px; font-weight: bold; cursor: pointer; color: #fff; }
.theme-dark .send-btn { background: linear-gradient(45deg, #00f2fe, #4facfe); }
.theme-dark .finish-btn { background: linear-gradient(45deg, #ff0844, #ffb199); }
.theme-light .send-btn { background: #4ECDC4; }
.theme-light .finish-btn { background: #FF6B6B; }
button:disabled { opacity: 0.5; cursor: not-allowed; transform: none !important; box-shadow: none !important; }

.mic-btn { width: 44px; height: 44px; border-radius: 50%; font-size: 18px; cursor: pointer; flex-shrink: 0; display: flex; align-items: center; justify-content: center; }
.theme-dark .mic-btn { background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.15); }
.theme-light .mic-btn { background: #f4f7f6; border: 1px solid #eee; }
.mic-btn.active { background: #ff0844; border-color: #ff0844; color: #fff; animation: mic-pulse 1.2s infinite; }
@keyframes mic-pulse { 0% { box-shadow: 0 0 0 0 rgba(255,8,68,0.5); } 100% { box-shadow: 0 0 0 12px rgba(255,8,68,0); } }

.sidebar-mask { position: fixed; inset: 0; background: rgba(0,0,0,0.35); z-index: 9; }
.sidebar { position: fixed; top: 0; left: 0; height: 100vh; width: 280px; z-index: 10; display: flex; flex-direction: column; transition: transform 0.3s ease; transform: translateX(-100%); }
.sidebar.open { transform: translateX(0); }
.theme-dark .sidebar { background: #1f2b38; border-right: 1px solid rgba(0,242,254,0.25); box-shadow: 4px 0 30px rgba(0,0,0,0.4); }
.theme-light .sidebar { background: #fff; border-right: 1px solid #f0f0f0; }
.sidebar-head { display: flex; justify-content: space-between; align-items: center; padding: 18px 18px 10px; }
.sidebar-head h3 { margin: 0; font-size: 16px; }
.theme-dark .sidebar-head h3 { color: #00f2fe; } .theme-light .sidebar-head h3 { color: #FF6B6B; }
.close-btn { background: transparent; border: none; cursor: pointer; font-size: 16px; opacity: 0.7; }
.new-chat-btn { margin: 0 18px 12px; padding: 10px; border-radius: 12px; cursor: pointer; font-size: 14px; }
.theme-dark .new-chat-btn { background: rgba(0,242,254,0.1); color: #00f2fe; border: 1px solid rgba(0,242,254,0.3); }
.theme-light .new-chat-btn { background: #FFF5B8; color: #d68a00; border: 1px solid #FFD166; }
.history-list { flex: 1; overflow-y: auto; padding: 0 12px 16px; }
.empty-history { text-align: center; font-size: 13px; opacity: 0.5; padding: 30px 0; }
.history-item { display: flex; align-items: center; gap: 8px; padding: 10px 12px; border-radius: 12px; margin-bottom: 8px; }
.theme-dark .history-item { background: rgba(255,255,255,0.08); } .theme-light .history-item { background: #f7f9f8; }
.history-main { flex: 1; min-width: 0; cursor: pointer; }
.history-title { font-size: 14px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.theme-dark .history-title { color: #e8eef2; } .theme-light .history-title { color: #333; }
.history-time { font-size: 12px; margin-top: 3px; opacity: 0.65; }
.del-btn { background: transparent; border: none; cursor: pointer; font-size: 14px; opacity: 0.6; }
</style>