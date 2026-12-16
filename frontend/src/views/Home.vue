<template>
  <div :class="['home-wrapper', isDarkMode ? 'theme-dark' : 'theme-light']">
    <div class="stars-container" v-show="isDarkMode"></div>
    <div class="planets-container" v-show="isDarkMode">
      <div class="planet planet-purple"><div class="ring"></div></div>
      <div class="planet planet-pink"></div>
      <div class="planet planet-dark"></div>
    </div>
    <div class="path-container" v-show="!isDarkMode">
      <div class="road"><div class="road-line"></div></div>
      <div class="offer-letter">
        <div class="envelope-icon">✉️</div>
        <div class="letter-content">
          <span class="title">Offer 已送达!</span>
          <span class="sub">Congratulations!</span>
        </div>
      </div>
    </div>
    <div class="hanging-stars" v-show="isDarkMode">
      <div class="hanging-item item-1"><div class="thread"></div><div class="star-glow">★</div></div>
      <div class="hanging-item item-2"><div class="thread"></div><div class="star-glow">★</div></div>
      <div class="hanging-item item-3"><div class="thread"></div><div class="star-glow">★</div></div>
      <div class="hanging-item item-4"><div class="thread"></div><div class="star-glow">★</div></div>
    </div>

    <div class="top-controls">
      <template v-if="currentUser">
        <button class="ctrl-btn" @click="logout">
          👤 {{ currentUser.username }} ({{ isEnglish ? 'Logout' : '退出' }})
        </button>
      </template>
      <template v-else>
        <button class="ctrl-btn" @click="openAuthModal('login')">
          🔑 {{ isEnglish ? 'Login / Register' : '登录 / 注册' }}
        </button>
      </template>
      <button class="ctrl-btn" @click="toggleLang">{{ isEnglish ? '中' : 'EN' }}</button>
      <button class="ctrl-btn" @click="toggleTheme">
        {{ isDarkMode ? (isEnglish ? '☀️ Light' : '☀️ 切换多巴胺风') : (isEnglish ? '🌙 Dark' : '🌙 切换星空风') }}
      </button>
    </div>

    <div class="content-box">
      <h1 class="main-title">{{ t.title }}</h1>
      <p class="sub-title">{{ isDarkMode ? t.subtitleDark : t.subtitleLight }}</p>

      <!-- 岗位卡片 -->
      <div class="cards-container">
        <div class="role-card card-java" @click="handleSelectJob('java_backend')">
          <div class="icon">☕</div>
          <h2>{{ t.javaTitle }}</h2>
          <p>{{ t.javaDesc }}</p>
          <div class="btn-arrow">{{ t.startBtn }} →</div>
        </div>
        <div class="role-card card-web" @click="handleSelectJob('web_frontend')">
          <div class="icon">🌐</div>
          <h2>{{ t.webTitle }}</h2>
          <p>{{ t.webDesc }}</p>
          <div class="btn-arrow">{{ t.startBtn }} →</div>
        </div>
      </div>

      <!-- 下方：简历管理 + 历史报告 -->
      <div class="cards-container extra-cards">
        <div class="role-card card-resume" @click="openResumeModal">
          <div class="icon">📄</div>
          <h2>{{ t.resumeCardTitle }}</h2>
          <p>{{ resumeList.length ? t.resumeCount.replace('{n}', resumeList.length) : t.resumeEmptyHint }}</p>
          <div class="btn-arrow">{{ t.manageResume }} →</div>
        </div>
        <div class="role-card card-history" @click="openHistoryCard">
          <div class="icon">📜</div>
          <h2>{{ t.historyTitle }}</h2>
          <p>{{ t.historyCardDesc }}</p>
          <div class="btn-arrow">{{ t.viewHistory }} →</div>
        </div>
      </div>
    </div>

    <!-- 面试配置弹窗 -->
    <div class="modal-overlay" v-if="showModal" @click.self="showModal = false">
      <div class="modal-card config-modal" :class="isDarkMode ? 'modal-dark' : 'modal-light'">
        <h2 class="modal-title">{{ t.configTitle }}</h2>
        <p class="modal-subtitle">{{ t.configSubtitle }}</p>

        <div class="config-label">{{ t.modeLabel }}</div>
        <div class="mode-options">
          <button class="mode-btn" :class="{ active: selectedMode === 'infinite' }" @click="selectedMode = 'infinite'">
            ♾️ {{ t.infiniteMode }}
          </button>
          <button class="mode-btn" :class="{ active: selectedMode === 'full_mock' }" @click="selectedMode = 'full_mock'">
            🎯 {{ t.fullMockMode }}
          </button>
        </div>

        <div class="config-label">{{ t.styleLabel }}</div>
        <div class="mode-options">
          <button class="mode-btn" :class="{ active: selectedStyle === 'normal' }" @click="selectedStyle = 'normal'">
            🙂 {{ t.normalStyle }}
          </button>
          <button class="mode-btn" :class="{ active: selectedStyle === 'strict' }" @click="selectedStyle = 'strict'">
            😤 {{ t.strictStyle }}
          </button>
        </div>

        <div class="config-label">{{ t.selectResumeLabel }}</div>
        <select v-model="selectedResumeId" class="modal-select">
          <option value="">{{ t.noResume }}</option>
          <option v-for="r in resumeList" :key="r.id" :value="r.id">{{ r.filename }}</option>
        </select>

        <div class="modal-actions">
          <button class="btn-cancel" @click="showModal = false">{{ t.cancelBtn }}</button>
          <button class="btn-confirm" @click="confirmStart">{{ t.confirmStart }}</button>
        </div>
      </div>
    </div>

    <!-- 简历管理弹窗 -->
    <div class="modal-overlay" v-if="showResumeModal" @click.self="showResumeModal = false">
      <div class="modal-card resume-modal" :class="isDarkMode ? 'modal-dark' : 'modal-light'">
        <h2 class="modal-title">📄 {{ t.resumeModalTitle }}</h2>
        <p class="modal-subtitle">{{ t.resumeModalSubtitle }}</p>

        <input type="file" accept=".txt,.md,.pdf,.docx" multiple class="file-input" @change="onResumeFilesChange" />
        <div v-if="resumeUploading" class="resume-status">{{ t.uploading }}</div>
        <div v-if="resumeUploadError" class="resume-status err">{{ resumeUploadError }}</div>

        <div class="resume-list">
          <div v-if="!resumeList.length" class="empty-history">{{ t.noResumeList }}</div>
          <div class="resume-item" v-for="r in resumeList" :key="r.id">
            <div class="resume-info">
              <div class="resume-name">📄 {{ r.filename }}</div>
              <div class="resume-preview">{{ (r.text || '').slice(0, 60) }}...</div>
            </div>
            <button class="del-btn" @click="deleteResume(r.id)">🗑</button>
          </div>
        </div>

        <div class="modal-actions">
          <button class="btn-cancel" style="flex:1" @click="showResumeModal = false">{{ t.closeBtn }}</button>
        </div>
      </div>
    </div>

    <!-- 登录/注册弹窗 -->
    <div class="modal-overlay" v-if="showAuthModal" @click.self="showAuthModal = false">
      <div class="modal-card" :class="isDarkMode ? 'modal-dark' : 'modal-light'">
        <h2 class="modal-title">{{ authMode === 'login' ? t.loginTitle : t.registerTitle }}</h2>
        <p class="modal-subtitle">{{ t.authSubtitle }}</p>
        <div class="auth-form">
          <input v-model="authForm.username" :placeholder="t.usernamePlaceholder" class="modal-input" />
          <input v-model="authForm.password" type="password" :placeholder="t.passwordPlaceholder" class="modal-input" @keyup.enter="submitAuth" />
          <p v-if="authError" class="auth-error">{{ authError }}</p>
        </div>
        <div class="modal-actions">
          <button class="btn-cancel" @click="showAuthModal = false">{{ t.cancelBtn }}</button>
          <button class="btn-confirm" @click="submitAuth">{{ authMode === 'login' ? t.loginBtn : t.registerBtn }}</button>
        </div>
        <p class="switch-auth" @click="authMode = authMode === 'login' ? 'register' : 'login'">
          {{ authMode === 'login' ? t.switchToRegister : t.switchToLogin }}
        </p>
      </div>
    </div>

    <!-- 历史报告弹窗 -->
    <div class="modal-overlay" v-if="showHistoryModal" @click.self="showHistoryModal = false">
      <div class="modal-card history-modal" :class="isDarkMode ? 'modal-dark' : 'modal-light'">
        <h2 class="modal-title">📜 {{ t.historyTitle }}</h2>
        <p class="modal-subtitle">{{ currentUser?.username }} {{ t.historySubtitle }}</p>
        <div class="history-list" v-if="historyList.length > 0">
          <div class="history-item" v-for="item in historyList" :key="item.id" @click="viewHistoryReport(item)">
            <div class="history-info">
              <span class="history-job">{{ item.job_type === 'java_backend' ? t.javaTitle : t.webTitle }}</span>
              <span class="history-time">{{ item.created_at }}</span>
            </div>
            <div class="history-score">{{ item.total_score }} <small>{{ t.points }}</small></div>
          </div>
        </div>
        <div v-else class="history-empty">{{ t.historyEmpty }}</div>
        <div class="modal-actions" style="margin-top: 20px;">
          <button class="btn-cancel" style="flex:1" @click="showHistoryModal = false">{{ t.closeBtn }}</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const API_BASE = ''

const isDarkMode = ref(route.query.theme ? route.query.theme !== 'light' : true)
const isEnglish = ref(route.query.lang ? route.query.lang === 'en' : localStorage.getItem('app_lang') === 'en')

const showModal = ref(false)
const selectedJob = ref('')
const selectedMode = ref('infinite')
const selectedStyle = ref('normal')
const selectedResumeId = ref('')

const resumeList = ref([])
const resumeUploading = ref(false)
const resumeUploadError = ref('')
const showResumeModal = ref(false)

const currentUser = ref(JSON.parse(localStorage.getItem('current_user') || 'null'))
const showAuthModal = ref(false)
const authMode = ref('login')
const authForm = ref({ username: '', password: '' })
const authError = ref('')

const showHistoryModal = ref(false)
const historyList = ref([])

const RESUME_KEY = 'interview_resumes'

const loadResumes = () => {
  try {
    resumeList.value = JSON.parse(localStorage.getItem(RESUME_KEY) || '[]')
  } catch {
    resumeList.value = []
  }
}
const persistResumes = () => localStorage.setItem(RESUME_KEY, JSON.stringify(resumeList.value))

onMounted(loadResumes)

const toggleTheme = () => {
  isDarkMode.value = !isDarkMode.value
  router.replace({ query: { ...route.query, theme: isDarkMode.value ? 'dark' : 'light' } })
}
const toggleLang = () => {
  isEnglish.value = !isEnglish.value
  localStorage.setItem('app_lang', isEnglish.value ? 'en' : 'zh')
  router.replace({ query: { ...route.query, lang: isEnglish.value ? 'en' : 'zh' } })
}

const dict = {
  zh: {
    title: '✨ AI 模拟面试平台 ✨',
    subtitleDark: '准备好探索你的职业宇宙了吗？请选择面试岗位',
    subtitleLight: '踏上阳光大道，去拿属于你的心动 Offer 吧！请选择岗位',
    javaTitle: 'Java 后端工程师',
    javaDesc: '考察 Java 基础、多线程、JVM、Spring 框架等核心知识',
    webTitle: 'Web 前端工程师',
    webDesc: '考察 HTML/CSS、JavaScript、Vue/React、浏览器原理等',
    startBtn: '开始面试',
    resumeCardTitle: '面试简历',
    resumeEmptyHint: '点击管理/上传多份简历',
    resumeCount: '已上传 {n} 份简历，点击管理',
    manageResume: '管理简历',
    historyTitle: '历史报告',
    historyCardDesc: '查看过往面试评估记录',
    viewHistory: '查看历史',
    configTitle: '开始面试配置',
    configSubtitle: '请选择面试模式与面试官风格',
    modeLabel: '面试模式',
    infiniteMode: '无限模式',
    fullMockMode: '完全模拟面试',
    styleLabel: '面试官风格',
    normalStyle: '正常模式',
    strictStyle: '严厉模式',
    selectResumeLabel: '选择简历（可选）',
    noResume: '不使用简历',
    cancelBtn: '取消',
    confirmStart: '开始面试',
    resumeModalTitle: '面试简历管理',
    resumeModalSubtitle: '支持上传多份简历，面试时可选一份',
    uploading: '正在解析简历...',
    noResumeList: '还没有上传简历',
    loginTitle: '欢迎回来',
    registerTitle: '创建新账号',
    authSubtitle: '登录后即可记录面试报告历史',
    usernamePlaceholder: '请输入用户名',
    passwordPlaceholder: '请输入密码',
    loginBtn: '登录',
    registerBtn: '注册',
    switchToRegister: '没有账号？点这里去注册',
    switchToLogin: '已有账号？点这里去登录',
    needLogin: '请先登录或注册账号再查看历史报告/开始面试',
    historySubtitle: '的报告记录',
    historyEmpty: '还没有历史报告',
    points: '分',
    closeBtn: '关闭'
  },
  en: {
    title: '✨ AI Mock Interview Platform ✨',
    subtitleDark: 'Ready to explore your career universe? Please select a role',
    subtitleLight: 'Step onto the sunny path to your dream Offer! Select your role',
    javaTitle: 'Java Backend Engineer',
    javaDesc: 'Evaluates Java basics, multithreading, JVM, Spring framework, etc.',
    webTitle: 'Web Frontend Engineer',
    webDesc: 'Evaluates HTML/CSS, JavaScript, Vue/React, browser principles, etc.',
    startBtn: 'Start Interview',
    resumeCardTitle: 'Resume',
    resumeEmptyHint: 'Click to manage/upload resumes',
    resumeCount: '{n} resumes uploaded',
    manageResume: 'Manage Resumes',
    historyTitle: 'History',
    historyCardDesc: 'View past interview reports',
    viewHistory: 'View History',
    configTitle: 'Interview Config',
    configSubtitle: 'Select mode and interviewer style',
    modeLabel: 'Mode',
    infiniteMode: 'Infinite Mode',
    fullMockMode: 'Full Mock Interview',
    styleLabel: 'Interviewer Style',
    normalStyle: 'Normal',
    strictStyle: 'Strict',
    selectResumeLabel: 'Select Resume (optional)',
    noResume: 'No resume',
    cancelBtn: 'Cancel',
    confirmStart: 'Start',
    resumeModalTitle: 'Resume Manager',
    resumeModalSubtitle: 'Upload multiple resumes, choose one when interviewing',
    uploading: 'Parsing resume...',
    noResumeList: 'No resume uploaded',
    loginTitle: 'Welcome Back',
    registerTitle: 'Create Account',
    authSubtitle: 'Login to save report history',
    usernamePlaceholder: 'Username',
    passwordPlaceholder: 'Password',
    loginBtn: 'Login',
    registerBtn: 'Register',
    switchToRegister: "Don't have an account? Register",
    switchToLogin: 'Already have an account? Login',
    needLogin: 'Please login first',
    historySubtitle: "'s report records",
    historyEmpty: 'No history reports yet',
    points: 'pts',
    closeBtn: 'Close'
  }
}
const t = computed(() => (isEnglish.value ? dict.en : dict.zh))

const openAuthModal = (mode) => {
  authMode.value = mode
  authError.value = ''
  authForm.value = { username: '', password: '' }
  showAuthModal.value = true
}
const submitAuth = async () => {
  authError.value = ''
  if (!authForm.value.username.trim() || !authForm.value.password) {
    authError.value = isEnglish.value ? 'Please fill all fields' : '请填写用户名和密码'
    return
  }
  try {
    const url = authMode.value === 'login' ? `${API_BASE}/api/auth/login` : `${API_BASE}/api/auth/register`
    const res = await axios.post(url, authForm.value)
    if (res.data.user) {
      currentUser.value = res.data.user
      localStorage.setItem('current_user', JSON.stringify(res.data.user))
      showAuthModal.value = false
    }
  } catch (e) {
    authError.value = e.response?.data?.detail || (isEnglish.value ? 'Operation failed' : '操作失败，请检查账号密码')
  }
}
const logout = () => {
  currentUser.value = null
  localStorage.removeItem('current_user')
}

const handleSelectJob = (jobType) => {
  if (!currentUser.value) {
    alert(t.value.needLogin)
    openAuthModal('login')
    return
  }
  selectedJob.value = jobType
  selectedMode.value = 'infinite'
  selectedStyle.value = localStorage.getItem('interview_style') === 'strict' ? 'strict' : 'normal'
  selectedResumeId.value = ''
  showModal.value = true
}

const confirmStart = () => {
  localStorage.setItem('interview_style', selectedStyle.value)
  const resume = resumeList.value.find(r => r.id === selectedResumeId.value) || null
  localStorage.setItem('interview_selected_resume', JSON.stringify(resume))
  router.push({
    path: '/interview',
    query: {
      job: selectedJob.value,
      lang: isEnglish.value ? 'en' : 'zh',
      theme: isDarkMode.value ? 'dark' : 'light',
      mode: selectedMode.value,
      style: selectedStyle.value
    }
  })
  showModal.value = false
}

const openResumeModal = () => {
  resumeUploadError.value = ''
  showResumeModal.value = true
}
const onResumeFilesChange = async (e) => {
  const files = Array.from(e.target.files || [])
  if (!files.length) return
  resumeUploadError.value = ''
  resumeUploading.value = true
  for (const file of files) {
    try {
      const form = new FormData()
      form.append('file', file)
      const res = await axios.post(`${API_BASE}/api/interview/upload-resume`, form, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      resumeList.value.unshift({
        id: res.data.resume_id,
        filename: file.name,
        text: res.data.text || ''
      })
      persistResumes()
    } catch (err) {
      resumeUploadError.value = err.response?.data?.detail || (isEnglish.value ? 'Resume parse failed' : '简历解析失败')
    }
  }
  resumeUploading.value = false
  e.target.value = ''
}
const deleteResume = (id) => {
  resumeList.value = resumeList.value.filter(r => r.id !== id)
  persistResumes()
}

const openHistoryCard = async () => {
  if (!currentUser.value) {
    alert(t.value.needLogin)
    openAuthModal('login')
    return
  }
  try {
    const res = await axios.get(`${API_BASE}/api/reports/${currentUser.value.id}`)
    historyList.value = res.data.reports || []
    showHistoryModal.value = true
  } catch {
    alert(isEnglish.value ? 'Failed to load history' : '获取历史记录失败，请检查后端是否启动')
  }
}
const viewHistoryReport = (item) => {
  localStorage.setItem('interview_report', JSON.stringify(item.report))
  router.push({
    path: '/report',
    query: { theme: isDarkMode.value ? 'dark' : 'light', lang: isEnglish.value ? 'en' : 'zh' }
  })
}
</script>

<style scoped>
.home-wrapper { width: 100vw; height: 100vh; display: flex; justify-content: center; align-items: center; margin: 0; padding: 0; overflow: hidden; position: relative; transition: background 0.8s ease; }
.theme-dark { background: radial-gradient(ellipse at bottom, #1B2735 0%, #090A0F 100%); }
.theme-light { background: linear-gradient(135deg, #FFDEE9 0%, #B5FFFC 100%); }

.path-container { position: absolute; top: 0; left: 0; width: 100%; height: 100%; z-index: 1; pointer-events: none; overflow: hidden; }
.road { position: absolute; bottom: -20vh; right: -20vw; width: 150vw; height: 120px; background: #FFD166; transform: rotate(-35deg); transform-origin: bottom right; box-shadow: 0 10px 30px rgba(255, 209, 102, 0.4); }
.road-line { position: absolute; top: 50%; left: 0; width: 100%; height: 6px; background: repeating-linear-gradient(to right, white 0, white 30px, transparent 30px, transparent 60px); transform: translateY(-50%); opacity: 0.9; }
.offer-letter { position: absolute; top: 15%; left: 10%; background: white; padding: 20px 30px; border-radius: 16px; display: flex; align-items: center; gap: 15px; box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1), 0 0 0 4px #FFD166; animation: float-letter 3s ease-in-out infinite alternate; }
.envelope-icon { font-size: 40px; }
.letter-content { display: flex; flex-direction: column; }
.letter-content .title { font-size: 20px; font-weight: 900; color: #FF6B6B; }
.letter-content .sub { font-size: 12px; color: #888; letter-spacing: 1px; }
@keyframes float-letter { 0% { transform: translateY(0px) rotate(-2deg); } 100% { transform: translateY(-20px) rotate(2deg); } }

.stars-container { position: absolute; top: 0; left: 0; width: 100vw; height: 100vh; overflow: hidden; z-index: 0; pointer-events: none; }
.stars-container::before, .stars-container::after { content: ""; position: absolute; top: 0; left: 0; width: 100vw; height: 200vh; background-image: radial-gradient(2px 2px at 20px 30px, #eee, rgba(0,0,0,0)), radial-gradient(2px 2px at 40px 70px, #fff, rgba(0,0,0,0)), radial-gradient(2px 2px at 50px 160px, #ddd, rgba(0,0,0,0)), radial-gradient(2px 2px at 90px 40px, #fff, rgba(0,0,0,0)), radial-gradient(2px 2px at 130px 80px, #fff, rgba(0,0,0,0)), radial-gradient(2px 2px at 160px 120px, #ddd, rgba(0,0,0,0)); background-repeat: repeat; background-size: 250px 250px; animation: stars-animation 120s linear infinite; opacity: 0.8; }
.stars-container::after { background-size: 400px 400px; animation: stars-animation 180s linear infinite; opacity: 0.5; }
@keyframes stars-animation { 0% { transform: translateY(0); } 100% { transform: translateY(-50%); } }

.planets-container { position: absolute; top: 0; left: 0; width: 100%; height: 100%; z-index: 1; pointer-events: none; overflow: hidden; }
.planet { position: absolute; border-radius: 50%; }
.planet-purple { width: 200px; height: 200px; bottom: -50px; left: -50px; background: radial-gradient(circle at 30% 30%, #6a11cb 0%, #2575fc 100%); box-shadow: inset -20px -20px 40px rgba(0,0,0,0.6), 0 0 50px rgba(37, 117, 252, 0.3); animation: float 12s ease-in-out infinite; }
.planet-purple .ring { position: absolute; top: 50%; left: 50%; width: 340px; height: 80px; transform: translate(-50%, -50%) rotate(-20deg); border-radius: 50%; border: 15px solid rgba(180, 200, 255, 0.2); border-top: 15px solid rgba(180, 200, 255, 0.6); }
.planet-pink { width: 100px; height: 100px; top: 40%; right: 8%; background: radial-gradient(circle at 30% 30%, #ff9a9e 0%, #fecfef 100%); box-shadow: inset -10px -10px 20px rgba(0,0,0,0.4), 0 0 40px rgba(255, 154, 158, 0.5); animation: float 8s ease-in-out infinite alternate; }
.planet-dark { width: 60px; height: 60px; top: 15%; left: 15%; background: radial-gradient(circle at 30% 30%, #4b6cb7 0%, #182848 100%); box-shadow: inset -5px -5px 15px rgba(0,0,0,0.8), 0 0 20px rgba(75, 108, 183, 0.3); animation: float 15s ease-in-out infinite; }
@keyframes float { 0% { transform: translateY(0px); } 50% { transform: translateY(-20px); } 100% { transform: translateY(0px); } }

.hanging-stars { position: absolute; top: 0; left: 0; width: 100%; height: 100%; z-index: 2; pointer-events: none; }
.hanging-item { position: absolute; top: 0; display: flex; flex-direction: column; align-items: center; transform-origin: top center; animation: swing 4s ease-in-out infinite alternate; }
.item-1 { left: 10vw; animation-delay: 0s; } .item-2 { left: 85vw; animation-delay: 1s; } .item-3 { left: 25vw; animation-delay: 2s; } .item-4 { left: 75vw; animation-delay: 0.5s; }
.thread { width: 2px; background: linear-gradient(to bottom, rgba(255,255,255,0.8), rgba(255,235,150,0.2)); box-shadow: 0 0 5px rgba(255,235,150,0.5); }
.item-1 .thread { height: 15vh; } .item-2 .thread { height: 25vh; } .item-3 .thread { height: 10vh; } .item-4 .thread { height: 30vh; }
.star-glow { color: #FFF5B8; font-size: 24px; margin-top: -5px; text-shadow: 0 0 10px #FFD166, 0 0 20px #FFD166; animation: twinkle 2s ease-in-out infinite alternate; }
.item-2 .star-glow, .item-4 .star-glow { font-size: 18px; } .item-3 .star-glow { font-size: 30px; }
@keyframes swing { 0% { transform: rotate(-8deg); } 100% { transform: rotate(8deg); } }
@keyframes twinkle { 0% { opacity: 0.6; transform: scale(0.9); } 100% { opacity: 1; transform: scale(1.1); } }

.top-controls { position: absolute; top: 25px; right: 30px; display: flex; gap: 10px; z-index: 10; flex-wrap: wrap; justify-content: flex-end; max-width: 70vw; }
.ctrl-btn { padding: 10px 16px; border-radius: 30px; cursor: pointer; font-weight: bold; font-size: 13px; transition: all 0.3s ease; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
.theme-dark .ctrl-btn { background: rgba(255, 255, 255, 0.1); color: #fff; border: 1px solid rgba(255, 255, 255, 0.2); }
.theme-dark .ctrl-btn:hover { background: rgba(255, 255, 255, 0.2); box-shadow: 0 0 15px rgba(255, 255, 255, 0.3); }
.theme-light .ctrl-btn { background: white; color: #FF6B6B; border: none; }
.theme-light .ctrl-btn:hover { background: #FF6B6B; color: white; box-shadow: 0 4px 15px rgba(255, 107, 107, 0.4); }

.content-box { position: relative; z-index: 3; text-align: center; display: flex; flex-direction: column; align-items: center; }
.main-title { font-size: 44px; font-weight: 900; margin-bottom: 8px; }
.theme-dark .main-title { background: linear-gradient(45deg, #00f2fe, #4facfe, #ff0844); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.theme-light .main-title { background: linear-gradient(45deg, #FF6B6B, #4ECDC4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.sub-title { font-size: 16px; margin-bottom: 30px; letter-spacing: 1px; }
.theme-dark .sub-title { color: #a0aab5; } .theme-light .sub-title { color: #666; }

.cards-container { display: flex; gap: 30px; justify-content: center; }
.extra-cards { margin-top: 22px; }
.role-card { width: 300px; padding: 28px 24px; border-radius: 22px; cursor: pointer; display: flex; flex-direction: column; align-items: center; transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275); }
.role-card:hover { transform: translateY(-10px) scale(1.03); }
.theme-dark .role-card { background: rgba(255, 255, 255, 0.05); backdrop-filter: blur(15px); border: 1px solid rgba(0, 242, 254, 0.2); box-shadow: 0 12px 30px rgba(0, 0, 0, 0.4); }
.theme-light .role-card { background: rgba(255, 255, 255, 0.88); border: 2px solid #FFD166; box-shadow: 0 12px 30px rgba(0,0,0,0.08); }
.theme-dark .card-web { border-color: rgba(255, 8, 68, 0.3); }
.theme-light .card-web, .theme-light .card-resume, .theme-light .card-history { border-color: #4ECDC4; }
.theme-dark .card-resume, .theme-dark .card-history { border-color: rgba(255, 255, 255, 0.15); }
.role-card h2 { font-size: 20px; margin: 0 0 10px 0; }
.theme-dark .role-card h2 { color: #fff; } .theme-light .role-card h2 { color: #2D3436; }
.role-card p { font-size: 13px; line-height: 1.5; margin-bottom: 16px; flex: 1; }
.theme-dark .role-card p { color: #a0aab5; } .theme-light .role-card p { color: #666; }
.icon { font-size: 42px; margin-bottom: 12px; }
.btn-arrow { font-weight: bold; font-size: 14px; padding: 8px 18px; border-radius: 24px; background: rgba(255,255,255,0.1); }
.theme-dark .btn-arrow { color: #fff; } .theme-light .btn-arrow { background: #f0f0f0; color: #555; }

.modal-overlay { position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: rgba(0, 0, 0, 0.45); backdrop-filter: blur(5px); display: flex; justify-content: center; align-items: center; z-index: 100; }
.modal-card { width: 420px; padding: 28px; border-radius: 24px; text-align: center; animation: modal-pop 0.3s; }
@keyframes modal-pop { 0% { transform: scale(0.85); opacity: 0; } 100% { transform: scale(1); opacity: 1; } }
.modal-light { background: #fff; box-shadow: 0 20px 40px rgba(0,0,0,0.12), 0 0 0 4px #FFD166; }
.modal-light .modal-title { color: #2D3436; } .modal-light .modal-subtitle { color: #888; }
.modal-dark { background: rgba(27, 39, 53, 0.96); border: 1px solid rgba(0, 242, 254, 0.3); box-shadow: 0 20px 40px rgba(0,0,0,0.6); }
.modal-dark .modal-title { color: #fff; } .modal-dark .modal-subtitle { color: #a0aab5; }
.modal-title { font-size: 21px; margin: 0 0 6px; font-weight: bold; }
.modal-subtitle { font-size: 13px; margin-bottom: 16px; }
.config-label { text-align: left; font-size: 13px; font-weight: bold; margin: 14px 0 8px; opacity: 0.85; }
.mode-options { display: flex; gap: 12px; margin-bottom: 8px; }
.mode-btn { flex: 1; padding: 12px 8px; border-radius: 14px; cursor: pointer; font-size: 14px; font-weight: bold; border: 2px solid transparent; background: rgba(255,255,255,0.08); color: inherit; transition: all 0.2s; }
.modal-light .mode-btn { background: #f4f7f6; color: #333; }
.mode-btn.active { border-color: #00f2fe; background: rgba(0,242,254,0.12); color: #00f2fe; }
.modal-light .mode-btn.active { border-color: #FFD166; background: #FFF5B8; color: #d68a00; }
.modal-select { width: 100%; padding: 10px 12px; border-radius: 12px; border: 1px solid rgba(150,150,150,0.35); background: rgba(255,255,255,0.08); color: inherit; font-size: 14px; outline: none; margin-bottom: 16px; }
.modal-light .modal-select { background: #f4f7f6; color: #333; }
.modal-actions { display: flex; gap: 12px; margin-top: 10px; }
.modal-actions button { flex: 1; padding: 12px; border-radius: 26px; border: none; font-size: 14px; font-weight: bold; cursor: pointer; }
.btn-cancel { background: #f0f0f0; color: #666; }
.modal-dark .btn-cancel { background: rgba(255,255,255,0.1); color: #ccc; }
.btn-confirm { background: #FF6B6B; color: white; }
.modal-dark .btn-confirm { background: #00f2fe; color: #000; }

.file-input { width: 100%; font-size: 12px; margin-bottom: 10px; }
.resume-status { font-size: 12px; text-align: left; margin-bottom: 6px; }
.resume-status.err { color: #ff4d4f; }
.resume-list { max-height: 240px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; text-align: left; margin-top: 10px; }
.resume-item { display: flex; justify-content: space-between; align-items: center; padding: 10px 12px; border-radius: 12px; background: rgba(255,255,255,0.06); }
.theme-light .resume-item { background: #f4f7f6; }
.resume-name { font-size: 14px; font-weight: bold; }
.resume-preview { font-size: 12px; opacity: 0.7; margin-top: 3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 260px; }
.del-btn { background: transparent; border: none; cursor: pointer; font-size: 15px; opacity: 0.7; }

.auth-form { display: flex; flex-direction: column; gap: 14px; margin-bottom: 18px; }
.modal-input { padding: 12px 16px; border-radius: 12px; border: 1px solid rgba(150,150,150,0.35); font-size: 14px; text-align: center; outline: none; background: rgba(255,255,255,0.08); color: inherit; }
.modal-light .modal-input { background: #f4f7f6; color: #333; }
.auth-error { color: #ff4d4f; font-size: 12px; margin: 0; }
.switch-auth { margin-top: 14px; font-size: 12px; cursor: pointer; text-decoration: underline; opacity: 0.8; }

.history-modal { width: 460px; max-height: 80vh; display: flex; flex-direction: column; }
.history-list { flex: 1; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; max-height: 45vh; }
.history-item { display: flex; justify-content: space-between; align-items: center; padding: 12px 16px; border-radius: 12px; cursor: pointer; text-align: left; background: rgba(255,255,255,0.06); }
.theme-light .history-item { background: #f4f7f6; }
.history-info { display: flex; flex-direction: column; gap: 4px; }
.history-job { font-weight: bold; font-size: 14px; }
.history-time { font-size: 12px; opacity: 0.65; }
.history-score { font-size: 22px; font-weight: 900; color: #00f2fe; }
.theme-light .history-score { color: #409EFF; }
.history-empty { padding: 26px 0; opacity: 0.7; font-size: 14px; }
</style>