<template>
  <div :class="['home-wrapper', isDarkMode ? 'theme-dark' : 'theme-light']">
    <div class="stars-container" v-show="isDarkMode"></div>

    <div class="planets-container" v-show="isDarkMode">
      <div class="planet planet-purple"><div class="ring"></div></div>
      <div class="planet planet-pink"></div>
      <div class="planet planet-dark"></div>
    </div>

    <div class="path-container" v-show="!isDarkMode">
      <div class="road">
        <div class="road-line"></div>
      </div>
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
      <!-- 明显展示面试官风格切换 -->
      <button class="ctrl-btn style-btn" :class="{ 'strict-active': isStrictMode }" @click="toggleStyle">
        {{ isStrictMode ? (isEnglish ? '😤 Strict Mode' : '😤 严厉模式') : (isEnglish ? '🙂 Normal Mode' : '🙂 正常模式') }}
      </button>

      <template v-if="currentUser">
        <button class="ctrl-btn user-btn" @click="openHistoryModal">
          📜 {{ isEnglish ? 'History' : '历史报告' }}
        </button>
        <button class="ctrl-btn" @click="logout">
          👤 {{ currentUser.username }} ({{ isEnglish ? 'Logout' : '退出' }})
        </button>
      </template>
      <template v-else>
        <button class="ctrl-btn" @click="openAuthModal('login')">
          🔑 {{ isEnglish ? 'Login / Register' : '登录 / 注册' }}
        </button>
      </template>

      <button class="ctrl-btn lang-btn" @click="toggleLang">
        {{ isEnglish ? '中' : 'EN' }}
      </button>
      <button class="ctrl-btn theme-btn" @click="toggleTheme">
        {{ isDarkMode ? (isEnglish ? '☀️ Light' : '☀️ 切换多巴胺风') : (isEnglish ? '🌙 Dark' : '🌙 切换星空风') }}
      </button>
    </div>

    <div class="content-box">
      <h1 class="main-title">{{ t.title }}</h1>
      <p class="sub-title">{{ isDarkMode ? t.subtitleDark : t.subtitleLight }}</p>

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
    </div>

    <!-- 面试配置弹窗：时长 + 题量 + 简历 -->
    <div class="modal-overlay" v-if="showModal" @click.self="showModal = false">
      <div class="modal-card config-modal" :class="isDarkMode ? 'modal-dark' : 'modal-light'">
        <div class="hourglass-wrapper">
          <div class="hourglass">
            <div class="glass-top"></div>
            <div class="glass-bottom"></div>
            <div class="sand-top"></div>
            <div class="sand-bottom"></div>
            <div class="sand-stream"></div>
          </div>
        </div>

        <h2 class="modal-title">{{ t.modalTitle }}</h2>
        <p class="modal-subtitle">{{ isStrictMode ? t.strictTip : t.modalSubtitle }}</p>

        <!-- 时长 -->
        <div class="config-label">{{ t.durationLabel }}</div>
        <div class="duration-options">
          <div
            v-for="time in [5, 10, 15, 20, 25]"
            :key="time"
            class="duration-btn"
            :class="{ active: selectedDuration === time }"
            @click="selectedDuration = time"
          >
            <span class="time-num">{{ time }}</span>
            <span class="time-unit">min</span>
          </div>
        </div>

        <!-- 题量 -->
        <div class="config-label">{{ t.questionCountLabel }}</div>
        <div class="duration-options">
          <div
            v-for="cnt in [3, 5, 8, 10]"
            :key="cnt"
            class="duration-btn"
            :class="{ active: selectedQuestionCount === cnt }"
            @click="selectedQuestionCount = cnt"
          >
            <span class="time-num">{{ cnt }}</span>
            <span class="time-unit">{{ t.questionsUnit }}</span>
          </div>
        </div>

        <!-- 简历上传 -->
        <div class="config-label">{{ t.resumeLabel }}</div>
        <div class="resume-box">
          <input
            type="file"
            accept=".txt,.md,.pdf,.docx"
            class="file-input"
            @change="onResumeFileChange"
          />
          <div v-if="resumeUploading" class="resume-status">{{ t.resumeParsing }}</div>
          <div v-else-if="resumeId" class="resume-status ok">
            ✅ {{ resumeFileName }}（{{ t.resumeReady }}）
          </div>
          <div v-else-if="resumeError" class="resume-status err">{{ resumeError }}</div>

          <textarea
            v-model="resumePasteText"
            class="resume-textarea"
            :placeholder="t.resumePastePlaceholder"
            rows="3"
          ></textarea>
        </div>

        <div class="modal-actions">
          <button class="btn-cancel" @click="showModal = false">{{ t.cancelBtn }}</button>
          <button class="btn-confirm" @click="confirmStart">{{ t.confirmBtn }}</button>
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
          <input
            v-model="authForm.password"
            type="password"
            :placeholder="t.passwordPlaceholder"
            class="modal-input"
            @keyup.enter="submitAuth"
          />
          <p v-if="authError" class="auth-error">{{ authError }}</p>
        </div>

        <div class="modal-actions">
          <button class="btn-cancel" @click="showAuthModal = false">{{ t.cancelBtn }}</button>
          <button class="btn-confirm" @click="submitAuth">
            {{ authMode === 'login' ? t.loginBtn : t.registerBtn }}
          </button>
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
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const API_BASE = ''

const isDarkMode = ref(route.query.theme ? route.query.theme !== 'light' : true)
const isEnglish = ref(
  route.query.lang ? route.query.lang === 'en' : localStorage.getItem('app_lang') === 'en'
)
const isStrictMode = ref(localStorage.getItem('interview_style') === 'strict')

const showModal = ref(false)
const selectedJob = ref('')
const selectedDuration = ref(10)
const selectedQuestionCount = ref(5)

// 简历状态
const resumeId = ref('')
const resumeFileName = ref('')
const resumePasteText = ref(localStorage.getItem('interview_resume_text') || '')
const resumeUploading = ref(false)
const resumeError = ref('')

const currentUser = ref(JSON.parse(localStorage.getItem('current_user') || 'null'))
const showAuthModal = ref(false)
const authMode = ref('login')
const authForm = ref({ username: '', password: '' })
const authError = ref('')

const showHistoryModal = ref(false)
const historyList = ref([])

const toggleTheme = () => {
  isDarkMode.value = !isDarkMode.value
  router.replace({
    query: { ...route.query, theme: isDarkMode.value ? 'dark' : 'light' }
  })
}

const toggleLang = () => {
  isEnglish.value = !isEnglish.value
  localStorage.setItem('app_lang', isEnglish.value ? 'en' : 'zh')
  router.replace({
    query: { ...route.query, lang: isEnglish.value ? 'en' : 'zh' }
  })
}

const toggleStyle = () => {
  isStrictMode.value = !isStrictMode.value
  localStorage.setItem('interview_style', isStrictMode.value ? 'strict' : 'normal')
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
    modalTitle: '面试配置',
    modalSubtitle: '请选择本次面试的时长、题量，并可上传简历',
    strictTip: '⚠️ 当前为严厉模式：高压追问，请做好准备！',
    durationLabel: '面试时长',
    questionCountLabel: '题目数量',
    questionsUnit: '题',
    resumeLabel: '上传简历（AI 将结合简历提问）',
    resumeParsing: '正在解析简历...',
    resumeReady: '已解析',
    resumePastePlaceholder: '或在此直接粘贴简历文本（可选）',
    cancelBtn: '取消',
    confirmBtn: '开启面试',
    loginTitle: '欢迎回来',
    registerTitle: '创建新账号',
    authSubtitle: '登录后即可记录你的面试报告历史',
    usernamePlaceholder: '请输入用户名',
    passwordPlaceholder: '请输入密码',
    loginBtn: '登录',
    registerBtn: '注册',
    switchToRegister: '没有账号？点这里去注册',
    switchToLogin: '已有账号？点这里去登录',
    needLogin: '请先登录或注册账号再开始面试哦！',
    historyTitle: '我的面试历史',
    historySubtitle: '的报告记录',
    historyEmpty: '还没有历史报告，快去面试一次吧！',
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
    modalTitle: 'Interview Config',
    modalSubtitle: 'Select duration, question count, and upload your resume',
    strictTip: '⚠️ Strict Mode: High pressure & deep follow-ups!',
    durationLabel: 'Duration',
    questionCountLabel: 'Question Count',
    questionsUnit: 'Qs',
    resumeLabel: 'Upload Resume (AI will ask based on it)',
    resumeParsing: 'Parsing resume...',
    resumeReady: 'parsed',
    resumePastePlaceholder: 'Or paste resume text here (optional)',
    cancelBtn: 'Cancel',
    confirmBtn: 'Start Now',
    loginTitle: 'Welcome Back',
    registerTitle: 'Create Account',
    authSubtitle: 'Login to save and view your interview report history',
    usernamePlaceholder: 'Username',
    passwordPlaceholder: 'Password',
    loginBtn: 'Login',
    registerBtn: 'Register',
    switchToRegister: "Don't have an account? Register",
    switchToLogin: 'Already have an account? Login',
    needLogin: 'Please login or register first!',
    historyTitle: 'My Interview History',
    historySubtitle: "'s report records",
    historyEmpty: 'No history reports yet. Go take an interview!',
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
    const url =
      authMode.value === 'login'
        ? `${API_BASE}/api/auth/login`
        : `${API_BASE}/api/auth/register`
    const res = await axios.post(url, authForm.value)
    if (res.data.user) {
      currentUser.value = res.data.user
      localStorage.setItem('current_user', JSON.stringify(res.data.user))
      showAuthModal.value = false
    }
  } catch (e) {
    authError.value =
      e.response?.data?.detail || (isEnglish.value ? 'Operation failed' : '操作失败，请检查账号密码')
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
  showModal.value = true
}

const onResumeFileChange = async (e) => {
  const file = e.target.files && e.target.files[0]
  if (!file) return
  resumeError.value = ''
  resumeUploading.value = true
  try {
    const form = new FormData()
    form.append('file', file)
    const res = await axios.post(`${API_BASE}/api/interview/upload-resume`, form, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    resumeId.value = res.data.resume_id
    resumeFileName.value = file.name
  } catch (err) {
    resumeError.value =
      err.response?.data?.detail || (isEnglish.value ? 'Resume parse failed' : '简历解析失败，可改用 txt 或直接粘贴文本')
    resumeId.value = ''
  } finally {
    resumeUploading.value = false
  }
}

const confirmStart = () => {
  // 如果只粘贴了简历文本，也存一下让面试页带过去
  if (resumePasteText.value.trim()) {
    localStorage.setItem('interview_resume_text', resumePasteText.value.trim())
  } else {
    localStorage.removeItem('interview_resume_text')
  }

  router.push({
    path: '/interview',
    query: {
      job: selectedJob.value,
      lang: isEnglish.value ? 'en' : 'zh',
      duration: selectedDuration.value,
      qcount: selectedQuestionCount.value,
      theme: isDarkMode.value ? 'dark' : 'light',
      style: isStrictMode.value ? 'strict' : 'normal',
      resume_id: resumeId.value || ''
    }
  })
  showModal.value = false
}

const openHistoryModal = async () => {
  if (!currentUser.value) return
  try {
    const res = await axios.get(`${API_BASE}/api/reports/${currentUser.value.id}`)
    historyList.value = res.data.reports || []
    showHistoryModal.value = true
  } catch (e) {
    alert(isEnglish.value ? 'Failed to load history' : '获取历史记录失败，请检查后端是否启动')
  }
}

const viewHistoryReport = (item) => {
  localStorage.setItem('interview_report', JSON.stringify(item.report))
  router.push({
    path: '/report',
    query: {
      theme: isDarkMode.value ? 'dark' : 'light',
      lang: isEnglish.value ? 'en' : 'zh'
    }
  })
}
</script>

<style scoped>
.home-wrapper {
  width: 100vw;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  margin: 0;
  padding: 0;
  overflow: hidden;
  position: relative;
  transition: background 0.8s ease;
}
.theme-dark {
  background: radial-gradient(ellipse at bottom, #1b2735 0%, #090a0f 100%);
}
.theme-light {
  background: linear-gradient(135deg, #ffdee9 0%, #b5fffc 100%);
}

.path-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
  pointer-events: none;
  overflow: hidden;
}
.road {
  position: absolute;
  bottom: -20vh;
  right: -20vw;
  width: 150vw;
  height: 120px;
  background: #ffd166;
  transform: rotate(-35deg);
  transform-origin: bottom right;
  box-shadow: 0 10px 30px rgba(255, 209, 102, 0.4);
}
.road-line {
  position: absolute;
  top: 50%;
  left: 0;
  width: 100%;
  height: 6px;
  background: repeating-linear-gradient(
    to right,
    white 0,
    white 30px,
    transparent 30px,
    transparent 60px
  );
  transform: translateY(-50%);
  opacity: 0.9;
}
.offer-letter {
  position: absolute;
  top: 15%;
  left: 10%;
  background: white;
  padding: 20px 30px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  gap: 15px;
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1), 0 0 0 4px #ffd166;
  animation: float-letter 3s ease-in-out infinite alternate;
}
.envelope-icon {
  font-size: 40px;
}
.letter-content {
  display: flex;
  flex-direction: column;
}
.letter-content .title {
  font-size: 20px;
  font-weight: 900;
  color: #ff6b6b;
}
.letter-content .sub {
  font-size: 12px;
  color: #888;
  letter-spacing: 1px;
}
@keyframes float-letter {
  0% {
    transform: translateY(0px) rotate(-2deg);
  }
  100% {
    transform: translateY(-20px) rotate(2deg);
  }
}

.stars-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
  z-index: 0;
  pointer-events: none;
}
.stars-container::before,
.stars-container::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100vw;
  height: 200vh;
  background-image: radial-gradient(2px 2px at 20px 30px, #eee, rgba(0, 0, 0, 0)),
    radial-gradient(2px 2px at 40px 70px, #fff, rgba(0, 0, 0, 0)),
    radial-gradient(2px 2px at 50px 160px, #ddd, rgba(0, 0, 0, 0)),
    radial-gradient(2px 2px at 90px 40px, #fff, rgba(0, 0, 0, 0)),
    radial-gradient(2px 2px at 130px 80px, #fff, rgba(0, 0, 0, 0)),
    radial-gradient(2px 2px at 160px 120px, #ddd, rgba(0, 0, 0, 0));
  background-repeat: repeat;
  background-size: 250px 250px;
  animation: stars-animation 120s linear infinite;
  opacity: 0.8;
}
.stars-container::after {
  background-size: 400px 400px;
  animation: stars-animation 180s linear infinite;
  opacity: 0.5;
}
@keyframes stars-animation {
  0% {
    transform: translateY(0);
  }
  100% {
    transform: translateY(-50%);
  }
}

.planets-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
  pointer-events: none;
  overflow: hidden;
}
.planet {
  position: absolute;
  border-radius: 50%;
}
.planet-purple {
  width: 200px;
  height: 200px;
  bottom: -50px;
  left: -50px;
  background: radial-gradient(circle at 30% 30%, #6a11cb 0%, #2575fc 100%);
  box-shadow: inset -20px -20px 40px rgba(0, 0, 0, 0.6), 0 0 50px rgba(37, 117, 252, 0.3);
  animation: float 12s ease-in-out infinite;
}
.planet-purple .ring {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 340px;
  height: 80px;
  transform: translate(-50%, -50%) rotate(-20deg);
  border-radius: 50%;
  border: 15px solid rgba(180, 200, 255, 0.2);
  border-top: 15px solid rgba(180, 200, 255, 0.6);
}
.planet-pink {
  width: 100px;
  height: 100px;
  top: 40%;
  right: 8%;
  background: radial-gradient(circle at 30% 30%, #ff9a9e 0%, #fecfef 100%);
  box-shadow: inset -10px -10px 20px rgba(0, 0, 0, 0.4), 0 0 40px rgba(255, 154, 158, 0.5);
  animation: float 8s ease-in-out infinite alternate;
}
.planet-dark {
  width: 60px;
  height: 60px;
  top: 15%;
  left: 15%;
  background: radial-gradient(circle at 30% 30%, #4b6cb7 0%, #182848 100%);
  box-shadow: inset -5px -5px 15px rgba(0, 0, 0, 0.8), 0 0 20px rgba(75, 108, 183, 0.3);
  animation: float 15s ease-in-out infinite;
}
@keyframes float {
  0% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-20px);
  }
  100% {
    transform: translateY(0px);
  }
}

.hanging-stars {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 2;
  pointer-events: none;
}
.hanging-item {
  position: absolute;
  top: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  transform-origin: top center;
  animation: swing 4s ease-in-out infinite alternate;
}
.item-1 {
  left: 10vw;
  animation-delay: 0s;
}
.item-2 {
  left: 85vw;
  animation-delay: 1s;
}
.item-3 {
  left: 25vw;
  animation-delay: 2s;
}
.item-4 {
  left: 75vw;
  animation-delay: 0.5s;
}
.thread {
  width: 2px;
  background: linear-gradient(to bottom, rgba(255, 255, 255, 0.8), rgba(255, 235, 150, 0.2));
  box-shadow: 0 0 5px rgba(255, 235, 150, 0.5);
}
.item-1 .thread {
  height: 15vh;
}
.item-2 .thread {
  height: 25vh;
}
.item-3 .thread {
  height: 10vh;
}
.item-4 .thread {
  height: 30vh;
}
.star-glow {
  color: #fff5b8;
  font-size: 24px;
  margin-top: -5px;
  text-shadow: 0 0 10px #ffd166, 0 0 20px #ffd166;
  animation: twinkle 2s ease-in-out infinite alternate;
}
.item-2 .star-glow,
.item-4 .star-glow {
  font-size: 18px;
}
.item-3 .star-glow {
  font-size: 30px;
}
@keyframes swing {
  0% {
    transform: rotate(-8deg);
  }
  100% {
    transform: rotate(8deg);
  }
}
@keyframes twinkle {
  0% {
    opacity: 0.6;
    transform: scale(0.9);
  }
  100% {
    opacity: 1;
    transform: scale(1.1);
  }
}

.top-controls {
  position: absolute;
  top: 25px;
  right: 30px;
  display: flex;
  gap: 10px;
  z-index: 10;
  flex-wrap: wrap;
  justify-content: flex-end;
  max-width: 75vw;
}
.ctrl-btn {
  padding: 10px 16px;
  border-radius: 30px;
  cursor: pointer;
  font-weight: bold;
  font-size: 13px;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}
.theme-dark .ctrl-btn {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  border: 1px solid rgba(255, 255, 255, 0.2);
}
.theme-dark .ctrl-btn:hover {
  background: rgba(255, 255, 255, 0.2);
  box-shadow: 0 0 15px rgba(255, 255, 255, 0.3);
}
.theme-light .ctrl-btn {
  background: white;
  color: #ff6b6b;
  border: none;
}
.theme-light .ctrl-btn:hover {
  background: #ff6b6b;
  color: white;
  box-shadow: 0 4px 15px rgba(255, 107, 107, 0.4);
}
.theme-dark .style-btn.strict-active {
  background: rgba(255, 8, 68, 0.25);
  border-color: #ff0844;
  color: #ff6b81;
  box-shadow: 0 0 15px rgba(255, 8, 68, 0.4);
}
.theme-light .style-btn.strict-active {
  background: #ff4d4f;
  color: #fff;
  box-shadow: 0 4px 15px rgba(255, 77, 79, 0.5);
}

.content-box {
  position: relative;
  z-index: 3;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.main-title {
  font-size: 48px;
  font-weight: 900;
  margin-bottom: 10px;
  transition: color 0.5s ease;
}
.theme-dark .main-title {
  background: linear-gradient(45deg, #00f2fe, #4facfe, #ff0844);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  text-shadow: 0 0 20px rgba(79, 172, 254, 0.4);
}
.theme-light .main-title {
  background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.sub-title {
  font-size: 18px;
  margin-bottom: 50px;
  letter-spacing: 2px;
  transition: color 0.5s ease;
}
.theme-dark .sub-title {
  color: #a0aab5;
}
.theme-light .sub-title {
  color: #666;
}

.cards-container {
  display: flex;
  gap: 40px;
}
.role-card {
  width: 320px;
  padding: 40px 30px;
  border-radius: 24px;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  transition: all 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}
.role-card:hover {
  transform: translateY(-15px) scale(1.05);
}
.theme-dark .role-card {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(15px);
  -webkit-backdrop-filter: blur(15px);
}
.theme-dark .card-java {
  border: 1px solid rgba(0, 242, 254, 0.3);
  box-shadow: 0 15px 35px rgba(0, 242, 254, 0.1);
}
.theme-dark .card-java:hover {
  border-color: #00f2fe;
  box-shadow: 0 15px 35px rgba(0, 242, 254, 0.4);
}
.theme-dark .card-web {
  border: 1px solid rgba(255, 8, 68, 0.3);
  box-shadow: 0 15px 35px rgba(255, 8, 68, 0.1);
}
.theme-dark .card-web:hover {
  border-color: #ff0844;
  box-shadow: 0 15px 35px rgba(255, 8, 68, 0.4);
}
.theme-dark .role-card h2 {
  color: #ffffff;
}
.theme-dark .role-card p {
  color: #a0aab5;
}
.theme-light .role-card {
  background: rgba(255, 255, 255, 0.85);
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.08);
}
.theme-light .card-java {
  border: 2px solid #ffd166;
}
.theme-light .card-java:hover {
  box-shadow: 0 15px 35px rgba(255, 209, 102, 0.4);
}
.theme-light .card-web {
  border: 2px solid #4ecdc4;
}
.theme-light .card-web:hover {
  box-shadow: 0 15px 35px rgba(78, 205, 196, 0.4);
}
.theme-light .role-card h2 {
  color: #2d3436;
}
.theme-light .role-card p {
  color: #555;
}
.icon {
  font-size: 60px;
  margin-bottom: 20px;
  transition: filter 0.3s;
}
.theme-dark .icon {
  filter: drop-shadow(0 0 15px rgba(255, 255, 255, 0.3));
}
.theme-light .icon {
  filter: drop-shadow(0 4px 10px rgba(0, 0, 0, 0.1));
}
.role-card h2 {
  font-size: 24px;
  margin: 0 0 15px 0;
  letter-spacing: 1px;
  transition: color 0.3s;
}
.role-card p {
  font-size: 14px;
  line-height: 1.6;
  margin-bottom: 30px;
  flex: 1;
  transition: color 0.3s;
}
.btn-arrow {
  font-weight: bold;
  font-size: 16px;
  padding: 10px 25px;
  border-radius: 30px;
  transition: all 0.3s;
}
.theme-dark .btn-arrow {
  background: rgba(255, 255, 255, 0.1);
  color: white;
}
.theme-dark .card-java:hover .btn-arrow {
  background: #00f2fe;
  color: #000;
  box-shadow: 0 0 15px #00f2fe;
}
.theme-dark .card-web:hover .btn-arrow {
  background: #ff0844;
  color: #fff;
  box-shadow: 0 0 15px #ff0844;
}
.theme-light .btn-arrow {
  background: #f0f0f0;
  color: #555;
}
.theme-light .card-java:hover .btn-arrow {
  background: #ffd166;
  color: white;
}
.theme-light .card-web:hover .btn-arrow {
  background: #4ecdc4;
  color: white;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(5px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 100;
}
.modal-card {
  width: 400px;
  padding: 30px;
  border-radius: 28px;
  text-align: center;
  position: relative;
  animation: modal-pop 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}
@keyframes modal-pop {
  0% {
    transform: scale(0.8);
    opacity: 0;
  }
  100% {
    transform: scale(1);
    opacity: 1;
  }
}
.modal-light {
  background: #ffffff;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1), 0 0 0 4px #ffd166;
}
.modal-light .modal-title {
  color: #2d3436;
}
.modal-light .modal-subtitle {
  color: #888;
}
.modal-light .duration-btn {
  background: #f4f7f6;
  border: 2px solid transparent;
  color: #333;
}
.modal-light .duration-btn.active {
  border-color: #ffd166;
  background: #fff5b8;
  color: #d68a00;
}
.modal-dark {
  background: rgba(27, 39, 53, 0.95);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(0, 242, 254, 0.3);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5), 0 0 20px rgba(0, 242, 254, 0.2);
}
.modal-dark .modal-title {
  color: #fff;
}
.modal-dark .modal-subtitle {
  color: #a0aab5;
}
.modal-dark .duration-btn {
  background: rgba(255, 255, 255, 0.05);
  border: 2px solid transparent;
  color: #ccc;
}
.modal-dark .duration-btn.active {
  border-color: #00f2fe;
  background: rgba(0, 242, 254, 0.1);
  color: #00f2fe;
  text-shadow: 0 0 10px rgba(0, 242, 254, 0.5);
}

.hourglass-wrapper {
  width: 100%;
  display: flex;
  justify-content: center;
  margin-bottom: 15px;
}
.hourglass {
  width: 50px;
  height: 90px;
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.glass-top,
.glass-bottom {
  width: 100%;
  height: 40px;
  border: 2px solid rgba(150, 150, 150, 0.4);
  background: rgba(255, 255, 255, 0.1);
  position: relative;
  overflow: hidden;
}
.glass-top {
  clip-path: polygon(0 0, 100% 0, 75% 100%, 25% 100%);
  border-radius: 6px 6px 0 0;
}
.glass-bottom {
  clip-path: polygon(25% 0, 75% 0, 100% 100%, 0 100%);
  border-radius: 0 0 6px 6px;
}
.sand-top,
.sand-bottom {
  position: absolute;
  left: 0;
  width: 100%;
  background: #ffd166;
}
.sand-top {
  bottom: 0;
  animation: sand-drop 4s infinite linear;
}
.sand-bottom {
  bottom: 0;
  height: 0%;
  animation: sand-fill 4s infinite linear;
}
.sand-stream {
  position: absolute;
  top: 40px;
  left: 50%;
  transform: translateX(-50%);
  width: 2px;
  height: 10px;
  background: #ffd166;
  animation: sand-flow 4s infinite linear;
  box-shadow: 0 0 4px #ffd166;
}
.modal-dark .sand-top,
.modal-dark .sand-bottom,
.modal-dark .sand-stream {
  background: #00f2fe;
  box-shadow: 0 0 10px #00f2fe;
}
.modal-dark .glass-top,
.modal-dark .glass-bottom {
  border-color: rgba(0, 242, 254, 0.4);
}
@keyframes sand-drop {
  0% {
    height: 100%;
  }
  100% {
    height: 0%;
  }
}
@keyframes sand-fill {
  0% {
    height: 0%;
  }
  100% {
    height: 100%;
  }
}
@keyframes sand-flow {
  0% {
    height: 10px;
    opacity: 1;
  }
  85% {
    height: 10px;
    opacity: 1;
  }
  100% {
    height: 0px;
    opacity: 0;
  }
}

.modal-title {
  font-size: 22px;
  margin: 0 0 5px;
  font-weight: bold;
}
.modal-subtitle {
  font-size: 14px;
  margin-bottom: 25px;
}
.duration-options {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 30px;
  justify-content: center;
}
.duration-btn {
  width: calc(33.33% - 10px);
  padding: 12px 0;
  border-radius: 16px;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  transition: all 0.2s;
}
.duration-btn:hover {
  transform: translateY(-2px);
}
.time-num {
  font-size: 24px;
  font-weight: 900;
  line-height: 1;
}
.time-unit {
  font-size: 12px;
  font-weight: bold;
  margin-top: 5px;
}
.modal-actions {
  display: flex;
  gap: 15px;
}
.modal-actions button {
  flex: 1;
  padding: 14px;
  border-radius: 30px;
  border: none;
  font-size: 15px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.2s;
}
.btn-cancel {
  background: #f0f0f0;
  color: #666;
}
.modal-dark .btn-cancel {
  background: rgba(255, 255, 255, 0.1);
  color: #ccc;
}
.btn-confirm {
  background: #ff6b6b;
  color: white;
}
.modal-dark .btn-confirm {
  background: #00f2fe;
  color: #000;
}
.btn-confirm:hover {
  transform: scale(1.02);
  box-shadow: 0 4px 15px rgba(255, 107, 107, 0.4);
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 15px;
  margin-bottom: 25px;
}
.modal-input {
  padding: 14px 18px;
  border-radius: 14px;
  border: 1px solid transparent;
  outline: none;
  font-size: 15px;
  text-align: center;
}
.modal-light .modal-input {
  background: #f4f7f6;
  color: #333;
  border-color: #e0e0e0;
}
.modal-light .modal-input:focus {
  border-color: #ffd166;
  background: #fff;
}
.modal-dark .modal-input {
  background: rgba(255, 255, 255, 0.08);
  color: #fff;
  border-color: rgba(255, 255, 255, 0.15);
}
.modal-dark .modal-input:focus {
  border-color: #00f2fe;
  box-shadow: 0 0 10px rgba(0, 242, 254, 0.2);
}
.auth-error {
  color: #ff4d4f;
  font-size: 13px;
  margin: 0;
}
.switch-auth {
  margin-top: 15px;
  font-size: 13px;
  cursor: pointer;
  text-decoration: underline;
  opacity: 0.8;
}
.modal-light .switch-auth {
  color: #666;
}
.modal-dark .switch-auth {
  color: #a0aab5;
}

.history-modal {
  width: 460px;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
}
.history-list {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 45vh;
  padding-right: 5px;
}
.history-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 18px;
  border-radius: 14px;
  cursor: pointer;
  transition: all 0.2s;
  text-align: left;
}
.modal-light .history-item {
  background: #f4f7f6;
  color: #333;
}
.modal-light .history-item:hover {
  background: #fff5b8;
  transform: translateX(4px);
}
.modal-dark .history-item {
  background: rgba(255, 255, 255, 0.05);
  color: #fff;
  border: 1px solid rgba(255, 255, 255, 0.08);
}
.modal-dark .history-item:hover {
  background: rgba(0, 242, 254, 0.1);
  border-color: #00f2fe;
  transform: translateX(4px);
}
.history-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.history-job {
  font-weight: bold;
  font-size: 15px;
}
.history-time {
  font-size: 12px;
  opacity: 0.65;
}
.history-score {
  font-size: 24px;
  font-weight: 900;
}
.modal-light .history-score {
  color: #409eff;
}
.modal-dark .history-score {
  color: #00f2fe;
  text-shadow: 0 0 10px rgba(0, 242, 254, 0.4);
}
.history-score small {
  font-size: 12px;
  font-weight: normal;
}
.history-empty {
  padding: 30px 0;
  opacity: 0.7;
  font-size: 14px;
}
</style>