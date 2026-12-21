<template>
  <div :class="['page-wrapper', isDarkMode ? 'theme-dark' : 'theme-light', isStrict ? 'strict-mode' : '']">
    <div class="stars-container" v-show="isDarkMode"></div>
    <div class="light-bg" v-show="!isDarkMode"><div class="road-light"><div class="road-line-light"></div></div></div>

    <div class="chat-card">
      <div class="header">
        <div class="header-left">
          <h2>🎤 {{ t.interviewTitle }}</h2>
          <div class="status">
            <span class="status-dot" :class="{ 'warning': isFullMock && timeLeft <= 60, 'strict-dot': isStrict }"></span>
            {{ isStrict ? t.strictInterviewer : t.interviewOnline }}
          </div>
          <span v-if="difficultyLabel" class="difficulty-badge">🎯 {{ difficultyLabel }}</span>
        </div>

        <div class="header-right">
          <button v-if="ttsSupported" class="icon-btn" :class="{ on: voicesOn }" :title="t.voiceSwitch" @click="toggleVoice">
            {{ voicesOn ? '🔊' : '🔇' }}
          </button>
          <button class="icon-btn" :title="t.newChat" @click="startNewConversation">➕</button>
          <div v-if="isFullMock" class="timer" :class="{ 'timer-warning': timeLeft <= 60 }">
            <span class="timer-ico">⏱️</span><span>{{ formattedTime }}</span>
          </div>
          <div v-else class="timer infinite-tag">♾️{{ t.infiniteTag }}</div>
          <button class="exit-btn" @click="exitInterview">{{ t.exit }}</button>
        </div>
      </div>

      <div class="chat-box" ref="chatBoxRef" @scroll="onChatScroll">
        <div v-for="(msg, idx) in messages" :key="idx" :class="['msg', msg.role]">
          <div v-if="msg.role === 'ai'" class="avatar ai-avatar" :style="avatarStyle(aiAvatar)">
            <img v-if="aiAvatar.type === 'image'" :src="aiAvatar.value" class="avatar-img" />
            <span v-else>{{ getAiAvatarValue(aiAvatar) }}</span>
          </div>

          <div class="bubble" v-html="formatText(msg.content)"></div>

          <button
            v-if="msg.role === 'ai' && ttsSupported"
            class="replay-btn"
            :class="{ active: speaking && speakingText === msg.content }"
            :title="speaking && speakingText === msg.content ? t.stop : t.replay"
            @click="onReplay(msg.content)"
          >{{ speaking && speakingText === msg.content ? '⏹' : '🔊' }}</button>

          <div v-if="msg.role === 'user'" class="avatar user-avatar" :style="avatarStyle(userAvatar)">
            <img v-if="userAvatar.type === 'image'" :src="userAvatar.value" class="avatar-img" />
            <span v-else>{{ userAvatar.value }}</span>
          </div>
        </div>

        <div v-if="isLoading" class="msg ai">
          <div class="avatar ai-avatar" :style="avatarStyle(aiAvatar)">
            <img v-if="aiAvatar.type === 'image'" :src="aiAvatar.value" class="avatar-img" />
            <span v-else>{{ getAiAvatarValue(aiAvatar) }}</span>
          </div>
          <div class="bubble loading-bubble">{{ t.thinking }}</div>
        </div>
      </div>

      <div class="float-btns">
        <button v-show="showTopBtn" class="float-btn" :title="t.backToTop" @click="scrollToTop">⬆️</button>
        <button v-show="showBottomBtn" class="float-btn" :title="t.backToBottom" @click="scrollToBottom">⬇️</button>
      </div>

      <div class="input-area">
        <textarea ref="inputRef" v-model="inputText" rows="1" @input="autoResize" @keydown="onInputKeydown"
          :placeholder="t.inputPlaceholder" :disabled="isLoading || isFinished || timeExpired"></textarea>
        <button v-if="recognitionSupported" class="mic-btn" :class="{ active: recording }" :title="t.mic" @click="toggleRecognition">🎤</button>
        <button class="send-btn" @click="send" :disabled="isLoading || !inputText.trim() || isFinished || timeExpired">
          {{ isLoading ? '...' : t.send }}
        </button>
        <button class="finish-btn" @click="() => finish(false)">{{ t.finish }}</button>
      </div>
    </div>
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
const difficulty = route.query.difficulty || ''

const difficultyLabel = computed(() => {
  if (!difficulty || difficulty === 'any') return ''
  if (!isEnglish) return difficulty
  return { '初级': 'Junior', '中级': 'Mid', '高级': 'Senior' }[difficulty] || difficulty
})

// 头像
const loadAvatar = (key, fallback) => {
  try { return JSON.parse(localStorage.getItem(key) || 'null') || fallback } catch { return fallback }
}
let currentUser = null
try { currentUser = JSON.parse(localStorage.getItem('current_user') || 'null') } catch { currentUser = null }
const scopedAvatarKey = (key) => currentUser ? `${key}_user_${currentUser.id}` : key
const userAvatar = ref(loadAvatar(scopedAvatarKey('user_avatar'), { type: 'emoji', value: '🙋‍♂️', bg: '' }))
const aiAvatar = ref(loadAvatar(scopedAvatarKey('ai_avatar'), { type: 'emoji', value: '', bg: '' }))
const loadRemoteAvatars = async () => {
  if (!currentUser) return
  try {
    const res = await axios.get(`/api/user/preferences/${currentUser.id}`)
    if (res.data.user_avatar) userAvatar.value = res.data.user_avatar
    if (res.data.ai_avatar) aiAvatar.value = res.data.ai_avatar
    localStorage.setItem(scopedAvatarKey('user_avatar'), JSON.stringify(userAvatar.value))
    localStorage.setItem(scopedAvatarKey('ai_avatar'), JSON.stringify(aiAvatar.value))
  } catch (e) {
    console.warn('加载远程头像失败:', e)
  }
}
const avatarStyle = (av) => (av && av.bg ? { background: av.bg } : {})
const getAiAvatarValue = (av) => (av && av.value ? av.value : (isStrict ? '😤' : '🤖'))

const selectedResume = ref(null)
try { selectedResume.value = JSON.parse(localStorage.getItem('interview_selected_resume') || 'null') } catch { selectedResume.value = null }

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
const showTopBtn = ref(false)
const showBottomBtn = ref(false)
const speaking = ref(false)
const speakingText = ref('')

const RecognitionCtor = window.SpeechRecognition || window.webkitSpeechRecognition
const recognitionSupported = !!RecognitionCtor
const ttsSupported = 'speechSynthesis' in window

let recognition = null
let typeTimer = null

const formattedTime = computed(() => {
  const m = Math.floor(timeLeft.value / 60).toString().padStart(2, '0')
  const s = (timeLeft.value % 60).toString().padStart(2, '0')
  return `${m}:${s}`
})

const dict = {
  zh: {
    interviewTitle: 'AI 智能模拟面试', interviewOnline: '面试官在线', strictInterviewer: '严厉面试官在线（高压模式）',
    infiniteTag: '无限模式', exit: '退出', send: '发送', finish: '结束', thinking: '正在思考...',
    inputPlaceholder: '大胆说出你的答案吧...', confirmExit: '确定要退出当前面试吗？未完成的记录将不会生成报告。',
    timeUp: '面试时间到！正在为你生成报告...', isGenerating: '正在生成报告，请稍候...', reportFail: '报告生成失败，可能触发了限流。',
    voiceSwitch: 'AI 语音播报开关', newChat: '新建对话', mic: '语音输入', replay: '重新朗读', stop: '停止朗读',
    backToTop: '回到顶部', backToBottom: '回到底部'
  },
  en: {
    interviewTitle: 'AI Mock Interview', interviewOnline: 'Interviewer Online', strictInterviewer: 'Strict Interviewer Online',
    infiniteTag: 'Infinite', exit: 'Exit', send: 'Send', finish: 'Finish', thinking: 'Thinking...',
    inputPlaceholder: 'Type your answer here...', confirmExit: 'Are you sure you want to exit? The report will not be generated.',
    timeUp: 'Time is up! Generating your report...', isGenerating: 'Generating report, please wait...', reportFail: 'Failed to generate report. Please try again.',
    voiceSwitch: 'Toggle AI voice', newChat: 'New chat', mic: 'Voice input', replay: 'Replay', stop: 'Stop speaking',
    backToTop: 'Back to top', backToBottom: 'Scroll to bottom'
  }
}
const t = computed(() => (isEnglish ? dict.en : dict.zh))

const escapeHtml = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
const formatText = (text) => {
  if (!text) return ''
  return escapeHtml(text).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\n/g, '<br>')
}

const autoResize = () => {
  const el = inputRef.value
  if (!el) return
  el.style.height = 'auto'
  el.style.height = Math.min(el.scrollHeight, MAX_INPUT_HEIGHT) + 'px'
  el.style.overflowY = el.scrollHeight > MAX_INPUT_HEIGHT ? 'auto' : 'hidden'
}

const onInputKeydown = (e) => {
  if (e.key === 'ArrowUp' && !e.isComposing) {
    const el = inputRef.value
    const isEmpty = !inputText.value.trim()
    const atStart = !el || (el.selectionStart === 0 && el.selectionEnd === 0)
    if (isEmpty || atStart) {
      const lastUserMsg = [...messages.value].reverse().find(m => m.role === 'user' && m.content)
      if (lastUserMsg) {
        e.preventDefault()
        inputText.value = lastUserMsg.content
        nextTick(() => {
          autoResize()
          if (inputRef.value) {
            inputRef.value.selectionStart = inputRef.value.selectionEnd = inputRef.value.value.length
          }
        })
        return
      }
    }
  }

  if (e.key === 'Enter' && !e.shiftKey) {
    if (e.isComposing || e.keyCode === 229) return
    e.preventDefault()
    send()
  }
}
watch(inputText, () => nextTick(autoResize))

const scrollToBottom = async () => { await nextTick(); if (chatBoxRef.value) chatBoxRef.value.scrollTop = chatBoxRef.value.scrollHeight }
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
    const n = `${v.name || ''} ${v.voiceURI || ''}`.toLowerCase()
    if (/xiaoxiao|晓晓/.test(n)) s += 60
    else if (/xiaoyi|晓伊/.test(n)) s += 55
    else if (/xiaohan|xiaomo|xiaoxuan|xiaomeng|晓涵|晓墨/.test(n)) s += 45
    if (/natural|online|neural/.test(n)) s += 40
    if (/tingting|meijia|yaoyao|huihui|female|woman/.test(n)) s += 25
    if (/kangkang|david|mark|zira|desktop/.test(n)) s -= 20
    if (/^zh-cn/i.test(v.lang)) s += 15
    if (isEnglish && /^en-us/i.test(v.lang)) s += 10
    return s
  }
  return pool.slice().sort((a, b) => score(b) - score(a))[0]
}

const cleanForSpeech = (text) => {
  return String(text || '')
    .replace(/\*\*(.+?)\*\*/g, '$1')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/[#>*_~\-]/g, ' ')
    .replace(/\n+/g, '，')
    .replace(/\s+/g, ' ')
    .trim()
}

const speak = (text) => {
  if (!ttsSupported || !text) return
  window.speechSynthesis.cancel()
  const plainText = cleanForSpeech(text)
  const utter = new SpeechSynthesisUtterance(plainText)
  utter.lang = isEnglish ? 'en-US' : 'zh-CN'
  utter.rate = isEnglish ? 1.0 : 1.35
  utter.pitch = 1.05
  utter.volume = 1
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

const typewrite = (fullText, msgIndex) => new Promise((resolve) => {
  let i = 0
  messages.value[msgIndex].content = ''
  if (typeTimer) clearInterval(typeTimer)
  const total = (fullText || '').length
  if (total === 0) { resolve(); return }
  const step = Math.max(1, Math.ceil(total / 35))
  typeTimer = setInterval(() => {
    i += step
    messages.value[msgIndex].content = fullText.slice(0, i)
    scrollToBottom()
    if (i >= total) { clearInterval(typeTimer); typeTimer = null; messages.value[msgIndex].content = fullText; resolve() }
  }, 20)
})

const REPORT_RECORDS_KEY = 'interview_report_records_v1'
const getReportRecords = () => { try { return JSON.parse(localStorage.getItem(REPORT_RECORDS_KEY) || '[]') } catch { return [] } }
const saveReportRecord = ({ sid, report, msgs, backendId, createdAt, difficultyValue }) => {
  const key = String(sid || '')
  const records = getReportRecords()
  const idx = records.findIndex(r => String(r.sessionId) === key)
  const existing = idx >= 0 ? records[idx] : null
  const record = {
    sessionId: key, backendId: backendId || existing?.backendId || '', job,
    jobLabel: job === 'java_backend' ? 'Java 后端工程师' : 'Web 前端工程师',
    mode, style: isStrict ? 'strict' : 'normal', difficulty: difficultyValue || '',
    resumeName: selectedResume.value?.filename || '', createdAt: existing?.createdAt || createdAt || Date.now(),
    
    
    score: report?.total_score ?? 0,
    report,
    messages: msgs,
    resumeId: selectedResume.value?.id || '',


  }
  if (idx >= 0) records[idx] = record; else records.unshift(record)
  localStorage.setItem(REPORT_RECORDS_KEY, JSON.stringify(records))
  return record
}

// 报告快照：过滤错误占位消息 + 去重连续重复的用户回答
const getDialogSnapshot = () => {
  const raw = messages.value.filter(m =>
    m.content &&
    !m.isError &&
    !m.content.includes('正在生成报告') &&
    !m.content.includes('面试时间到')
  )
  const cleaned = []
  for (const m of raw) {
    const content = m.content.trim()
    if (!content) continue
    if (
      m.role === 'user' &&
      cleaned.length &&
      cleaned[cleaned.length - 1].role === 'user' &&
      cleaned[cleaned.length - 1].content.trim() === content
    ) {
      continue
    }
    cleaned.push({ role: m.role, content: m.content })
  }
  return cleaned
}

const initInterview = async () => {
  const res = await axios.post(`${API_BASE}/api/interview/start`, {
    job_type: job, style: isStrict ? 'strict' : 'normal', lang: isEnglish ? 'en' : 'zh', mode,
    difficulty: difficulty === 'any' ? '' : difficulty,
    resume_id: selectedResume.value?.id || '', resume_text: selectedResume.value?.text || ''
  })
  sessionId.value = res.data.session_id
  messages.value.push({ role: 'ai', content: res.data.message })
  scrollToBottom()
  if (isFullMock && res.data.duration_minutes) { timeLeft.value = res.data.duration_minutes * 60; startTimer() }
  else { timeLeft.value = 0 }
}

const generateReportAndSave = async () => {
  const user = JSON.parse(localStorage.getItem('current_user') || 'null')
  const userId = user?.id || 1

  const res = await axios.post(
    `${API_BASE}/api/interview/report?session_id=${sessionId.value}&job_type=${job}&user_id=${userId}`
  )
  const data = res.data || {}
  const report = data.report || (data.dimensions || data.total_score != null ? data : null)
  if (!report || typeof report !== 'object') {
    throw new Error('报告数据为空')
  }

  const msgs = getDialogSnapshot()
  const backendId = data.id || data.report_id || data.report?.id || ''
  const backendCreatedAt = data.created_at || data.report?.created_at || ''
  const difficultyValue = data.difficulty || (difficulty === 'any' ? '' : difficulty)

  localStorage.setItem('interview_report', JSON.stringify(report))
  localStorage.setItem('interview_report_session', JSON.stringify({
    sessionId: sessionId.value, backendId, job,
    jobLabel: job === 'java_backend' ? 'Java 后端工程师' : 'Web 前端工程师',
    mode, style: isStrict ? 'strict' : 'normal', difficulty: difficultyValue,
    resumeName: selectedResume.value?.filename || '', messages: msgs, report,
    

    resumeId: selectedResume.value?.id || '',


    createdAt: backendCreatedAt || Date.now(),
    userAvatar: userAvatar.value, aiAvatar: aiAvatar.value
  }))
  saveReportRecord({ sid: sessionId.value, report, msgs, backendId, createdAt: backendCreatedAt || Date.now(), difficultyValue })
  return report
}

const startNewConversation = async () => {
  const hasUser = messages.value.some(m => m.role === 'user')
  if (hasUser && !isFinished.value && sessionId.value) {
    try {
      isFinished.value = true; stopSpeak(); isLoading.value = true
      await generateReportAndSave()
    } catch (e) { console.warn('新建对话前生成上一轮报告失败', e) }
    finally { isLoading.value = false }
  }
  messages.value = []; inputText.value = ''; sessionId.value = ''; isFinished.value = false; timeExpired.value = false; stopSpeak()
  try { await initInterview() } catch { alert('后端连接失败，请检查服务是否启动！') }
}

onMounted(async () => {
  nextTick(autoResize)
  loadRemoteAvatars()
  try {
    await initInterview()
    if (voicesOn.value) speak(messages.value[0]?.content)
  } catch { alert('后端连接失败，请检查服务是否启动！') }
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
        clearInterval(timerInterval); timeExpired.value = true
        if (!isLoading.value && !isFinished.value) finish(true)
      }
    }
  }, 1000)
}

const send = async () => {
  if (!inputText.value.trim() || isLoading.value || isFinished.value) return
  if (isFullMock && timeLeft.value <= 0) { finish(true); return }

  messages.value.push({ role: 'user', content: inputText.value })
  const text = inputText.value
  inputText.value = ''
  isLoading.value = true
  scrollToBottom()

  try {
    const res = await axios.post(`${API_BASE}/api/interview/chat`, { session_id: sessionId.value, user_text: text })
    const reply = res.data.reply
    const serverFinished = !!res.data.is_finished
    const isError = !!res.data.is_error

    messages.value.push({ role: 'ai', content: '', isError })
    const aiIdx = messages.value.length - 1
    await typewrite(reply, aiIdx)
    messages.value[aiIdx].isError = isError

    if (voicesOn.value) speak(reply)
    if (serverFinished) { await finish(true, true); return }
  } catch {
    messages.value.push({ role: 'ai', content: '网络开小差了...', isError: true })
  } finally { isLoading.value = false }

  if (isFullMock && timeExpired.value && !isFinished.value) finish(true)
}

const finish = async (isTimeOut = false, skipEndingMsg = false) => {
  if (isFinished.value) return
  isFinished.value = true
  stopSpeak()
  if (!skipEndingMsg) {
    messages.value.push({ role: 'ai', content: isTimeOut ? t.value.timeUp : t.value.isGenerating })
    scrollToBottom()
  }
  isLoading.value = true
  try {
    await generateReportAndSave()
    setTimeout(() => {
      router.push({ path: '/report', query: { theme: isDarkMode ? 'dark' : 'light', lang: isEnglish ? 'en' : 'zh' } })
    }, 1000)
  } catch {
    alert(t.value.reportFail); isFinished.value = false
  } finally { isLoading.value = false }
}

const exitInterview = async () => {
  if (!confirm(t.value.confirmExit)) return
  const hasUser = messages.value.some(m => m.role === 'user')
  if (hasUser && !isFinished.value && sessionId.value) {
    try {
      isFinished.value = true; stopSpeak(); isLoading.value = true
      await generateReportAndSave()
    } catch (e) { console.warn('退出时生成报告失败', e) }
    finally { isLoading.value = false }
  }
  router.push({ path: '/', query: { theme: isDarkMode ? 'dark' : 'light', lang: isEnglish ? 'en' : 'zh' } })
}
</script>

<style scoped>
.page-wrapper{width:100vw;height:100vh;display:flex;justify-content:center;align-items:center;margin:0;padding:0;overflow:hidden;position:relative;transition:background .8s ease}
.theme-dark{background:radial-gradient(ellipse at bottom,#1B2735 0%,#090A0F 100%)}
.theme-light{background:linear-gradient(135deg,#FFDEE9 0%,#B5FFFC 100%)}
.theme-dark.strict-mode{background:radial-gradient(ellipse at bottom,#2a1018 0%,#090A0F 100%)}
.stars-container{position:absolute;top:0;left:0;width:100vw;height:100vh;overflow:hidden;z-index:0;pointer-events:none}
.stars-container::before,.stars-container::after{content:"";position:absolute;top:0;left:0;width:100vw;height:200vh;background-image:radial-gradient(2px 2px at 20px 30px,#eee,rgba(0,0,0,0)),radial-gradient(2px 2px at 40px 70px,#fff,rgba(0,0,0,0)),radial-gradient(2px 2px at 50px 160px,#ddd,rgba(0,0,0,0)),radial-gradient(2px 2px at 90px 40px,#fff,rgba(0,0,0,0)),radial-gradient(2px 2px at 130px 80px,#fff,rgba(0,0,0,0)),radial-gradient(2px 2px at 160px 120px,#ddd,rgba(0,0,0,0));background-repeat:repeat;background-size:250px 250px;animation:stars-animation 120s linear infinite;opacity:.8}
.stars-container::after{background-size:400px 400px;animation:stars-animation 180s linear infinite;opacity:.5}
@keyframes stars-animation{0%{transform:translateY(0)}100%{transform:translateY(-50%)}}
.light-bg{position:absolute;top:0;left:0;width:100vw;height:100vh;overflow:hidden;z-index:0}
.road-light{position:absolute;bottom:-20vh;right:-20vw;width:150vw;height:120px;background:rgba(255,209,102,.4);transform:rotate(-35deg);transform-origin:bottom right}
.road-line-light{position:absolute;top:50%;left:0;width:100%;height:6px;background:repeating-linear-gradient(to right,rgba(255,255,255,.6) 0,rgba(255,255,255,.6) 30px,transparent 30px,transparent 60px);transform:translateY(-50%)}
.chat-card{position:relative;z-index:2;width:75vw;height:85vh;max-width:1000px;max-height:900px;border-radius:24px;display:flex;flex-direction:column;overflow:hidden;transition:all .5s ease}
.theme-dark .chat-card{background:rgba(255,255,255,.05);backdrop-filter:blur(15px);border:1px solid rgba(0,242,254,.2);box-shadow:0 15px 50px rgba(0,0,0,.6),0 0 20px rgba(0,242,254,.1)}
.theme-dark.strict-mode .chat-card{border-color:rgba(255,8,68,.45);box-shadow:0 15px 50px rgba(0,0,0,.7),0 0 25px rgba(255,8,68,.25)}
.theme-light .chat-card{background:rgba(255,255,255,.85);box-shadow:0 15px 50px rgba(0,0,0,.1),0 0 0 4px rgba(255,209,102,.3)}
.theme-light.strict-mode .chat-card{box-shadow:0 15px 50px rgba(0,0,0,.1),0 0 0 4px rgba(255,77,79,.5)}
.header{padding:18px 25px;display:flex;justify-content:space-between;align-items:center;flex-shrink:0}
.theme-dark .header{background:rgba(0,0,0,.3);border-bottom:1px solid rgba(255,255,255,.05)}
.theme-light .header{background:rgba(255,255,255,.5);border-bottom:1px solid #f0f0f0}
.voice-notice{flex-shrink:0;display:flex;align-items:center;gap:12px;justify-content:center;padding:9px 18px;font-size:12px;line-height:1.5;text-align:center;background:rgba(255,193,7,.14);color:#ffd166;border-bottom:1px solid rgba(255,193,7,.35)}
.theme-light .voice-notice{background:#fff7e0;color:#a06a00;border-bottom-color:#ffe0a3}
.voice-notice-link{color:#00f2fe;font-weight:bold;text-decoration:underline;white-space:nowrap}
.theme-light .voice-notice-link{color:#d68a00}
.header-left{display:flex;align-items:center;gap:20px}.header-right{display:flex;align-items:center;gap:10px}
.header h2{margin:0;font-size:18px}.theme-dark .header h2{color:#00f2fe;text-shadow:0 0 10px rgba(0,242,254,.4)}
.theme-dark.strict-mode .header h2{color:#ff4d6d;text-shadow:0 0 10px rgba(255,8,68,.5)}.theme-light .header h2{color:#FF6B6B}
.status{display:flex;align-items:center;font-size:13px}.theme-dark .status{color:#a0aab5}.theme-light .status{color:#666}
.status-dot{width:8px;height:8px;border-radius:50%;margin-right:6px}
.theme-dark .status-dot{background-color:#00f2fe;box-shadow:0 0 8px #00f2fe}.theme-light .status-dot{background-color:#4ECDC4;box-shadow:0 0 8px #4ECDC4}
.status-dot.strict-dot,.status-dot.warning{background-color:#ff0844 !important;box-shadow:0 0 8px #ff0844 !important}
.difficulty-badge{font-size:12px;padding:3px 10px;border-radius:12px;background:rgba(0,242,254,.12);color:#00f2fe;border:1px solid rgba(0,242,254,.3);white-space:nowrap}
.theme-light .difficulty-badge{background:#fff5b8;color:#d68a00;border-color:#FFD166}
.timer{font-size:18px;font-weight:bold;font-family:monospace;padding:5px 15px;border-radius:20px;transition:all .3s;display:flex;align-items:center;gap:6px}
.timer-ico{font-family:initial}.theme-dark .timer{background:rgba(0,242,254,.1);color:#00f2fe;border:1px solid rgba(0,242,254,.3)}
.theme-light .timer{background:#FFF5B8;color:#d68a00;border:1px solid #FFD166}
.infinite-tag{font-family:inherit;font-size:14px}.timer-warning{animation:blink 1s infinite alternate}
@keyframes blink{0%{opacity:.5}100%{opacity:1}}
.theme-dark .timer-warning{background:rgba(255,8,68,.2);color:#ff0844;border-color:#ff0844}
.theme-light .timer-warning{background:#ffebeb;color:#ff4d4f;border-color:#ff4d4f}
.exit-btn{padding:6px 14px;border-radius:20px;font-size:13px;cursor:pointer;transition:all .3s}
.theme-dark .exit-btn{background:transparent;color:#a0aab5;border:1px solid rgba(255,255,255,.2)}
.theme-dark .exit-btn:hover{background:#ff0844;color:#fff;border-color:#ff0844}
.theme-light .exit-btn{background:#f4f7f6;color:#666;border:none}.theme-light .exit-btn:hover{background:#ff4d4f;color:#fff}
.icon-btn{width:34px;height:34px;border-radius:50%;font-size:15px;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:all .3s}
.theme-dark .icon-btn{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.15);color:#cfd6dd}
.theme-dark .icon-btn:hover{border-color:#00f2fe;color:#00f2fe}
.theme-light .icon-btn{background:#f4f7f6;border:1px solid #eee;color:#666}.theme-light .icon-btn:hover{border-color:#4ECDC4;color:#4ECDC4}
.icon-btn.on{box-shadow:0 0 10px rgba(0,242,254,.4)}
.icon-btn.disabled,.mic-btn.disabled{opacity:.45;cursor:not-allowed}
.chat-box{flex:1;padding:20px;overflow-y:auto;display:flex;flex-direction:column;gap:15px}
.theme-dark .chat-box{background:rgba(0,0,0,.1)}.theme-light .chat-box{background:#fafafa}
.msg{display:flex;align-items:flex-end;gap:10px;max-width:85%}.ai{align-self:flex-start}.user{align-self:flex-end}
.bubble{padding:12px 18px;border-radius:20px;font-size:15px;line-height:1.5;word-wrap:break-word}
.theme-dark .bubble{backdrop-filter:blur(5px)}.theme-light .bubble{box-shadow:0 4px 10px rgba(0,0,0,.04)}
.theme-dark .ai .bubble{background:rgba(0,242,254,.1);color:#e0e0e0;border:1px solid rgba(0,242,254,.3);border-bottom-left-radius:4px}
.theme-dark.strict-mode .ai .bubble{background:rgba(255,8,68,.12);color:#ffe0e6;border-color:rgba(255,8,68,.45)}
.theme-light .ai .bubble{background:#FFF5B8;color:#333;border-bottom-left-radius:4px;border:1px solid #FFD166}
.theme-light.strict-mode .ai .bubble{background:#ffe4e6;border-color:#ff4d4f}
.theme-dark .user .bubble{background:rgba(255,8,68,.15);color:#fff;border:1px solid rgba(255,8,68,.4);border-bottom-right-radius:4px}
.theme-light .user .bubble{background:#A8E6CF;color:#2D3436;border-bottom-right-radius:4px;border:1px solid #4ECDC4}
.avatar{width:36px;height:36px;border-radius:50%;display:flex;justify-content:center;align-items:center;font-size:18px;flex-shrink:0;overflow:hidden}
.avatar-img{width:100%;height:100%;object-fit:cover;border-radius:50%;display:block}
.theme-dark .avatar{background:rgba(255,255,255,.1);box-shadow:0 4px 10px rgba(0,0,0,.3)}
.theme-light .avatar{background:#fff;box-shadow:0 4px 10px rgba(0,0,0,.1)}
.replay-btn{align-self:center;background:transparent;border:none;cursor:pointer;font-size:15px;opacity:.7;padding:2px}
.replay-btn.active{opacity:1;color:#ff4d6d;animation:blink 1s infinite alternate}
.loading-bubble{font-style:italic;opacity:.7;animation:blink 1s infinite alternate}
.float-btns{position:absolute;right:18px;top:50%;transform:translateY(-50%);display:flex;flex-direction:column;gap:10px;z-index:5}
.float-btn{width:36px;height:36px;border-radius:50%;cursor:pointer;font-size:15px;display:flex;align-items:center;justify-content:center;border:1px solid rgba(255,255,255,.2)}
.theme-dark .float-btn{background:rgba(0,0,0,.4);color:#cfd6dd}.theme-light .float-btn{background:#fff;color:#666;box-shadow:0 4px 10px rgba(0,0,0,.1)}
.input-area{padding:15px 20px;display:flex;gap:12px;align-items:flex-end;flex-shrink:0}
.theme-dark .input-area{background:rgba(0,0,0,.4);border-top:1px solid rgba(255,255,255,.05)}
.theme-light .input-area{background:#fff;border-top:1px solid #f0f0f0}
.input-area textarea{flex:1;padding:12px 18px;border-radius:20px;font-size:14px;line-height:1.5;font-family:inherit;outline:none;resize:none;box-sizing:border-box;min-height:44px;max-height:140px;overflow-y:hidden;white-space:pre-wrap;word-break:break-word}
.theme-dark .input-area textarea{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);color:#fff}
.theme-dark .input-area textarea:focus{border-color:#00f2fe;box-shadow:0 0 10px rgba(0,242,254,.2)}
.theme-dark.strict-mode .input-area textarea:focus{border-color:#ff0844;box-shadow:0 0 10px rgba(255,8,68,.3)}
.theme-light .input-area textarea{background:#f4f7f6;border:1px solid transparent;color:#333}
.theme-light .input-area textarea:focus{background:#fff;border-color:#FFD166;box-shadow:0 0 10px rgba(255,209,102,.2)}
.send-btn,.finish-btn{padding:12px 20px;border:none;border-radius:30px;font-size:14px;font-weight:bold;cursor:pointer;color:#fff}
.theme-dark .send-btn{background:linear-gradient(45deg,#00f2fe,#4facfe)}.theme-dark .finish-btn{background:linear-gradient(45deg,#ff0844,#ffb199)}
.theme-light .send-btn{background:#4ECDC4}.theme-light .finish-btn{background:#FF6B6B}
button:disabled{opacity:.5;cursor:not-allowed;transform:none !important;box-shadow:none !important}
.mic-btn{width:44px;height:44px;border-radius:50%;font-size:18px;cursor:pointer;flex-shrink:0;display:flex;align-items:center;justify-content:center}
.theme-dark .mic-btn{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.15)}
.theme-light .mic-btn{background:#f4f7f6;border:1px solid #eee}
.mic-btn.active{background:#ff0844;border-color:#ff0844;color:#fff;animation:mic-pulse 1.2s infinite}
@keyframes mic-pulse{0%{box-shadow:0 0 0 0 rgba(255,8,68,.5)}100%{box-shadow:0 0 0 12px rgba(255,8,68,0)}}
.bubble :deep(strong){font-weight:700}
</style>