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

      <button class="ctrl-btn avatar-btn" @click="openAvatarModal">
        <span class="top-avatar" :style="avatarStyle(userAvatar)">
          <img v-if="userAvatar.type === 'image'" :src="userAvatar.value" class="avatar-img" />
          <span v-else>{{ userAvatar.value }}</span>
        </span>
        🎨 {{ isEnglish ? 'Avatar' : '头像' }}
      </button>

      <button class="ctrl-btn" @click="toggleLang">{{ isEnglish ? '中' : 'EN' }}</button>
      <button class="ctrl-btn" @click="toggleTheme">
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

        <div class="config-label">{{ t.difficultyLabel }}</div>
        <div class="mode-options difficulty-options">
          <button class="mode-btn" :class="{ active: selectedDifficulty === '' }" @click="selectedDifficulty = ''">
            🎲 {{ t.difficultyAny }}
          </button>
          <button class="mode-btn" :class="{ active: selectedDifficulty === '初级' }" @click="selectedDifficulty = '初级'">
            🌱 {{ isEnglish ? 'Junior' : '初级' }}
          </button>
          <button class="mode-btn" :class="{ active: selectedDifficulty === '中级' }" @click="selectedDifficulty = '中级'">
            🌿 {{ isEnglish ? 'Mid' : '中级' }}
          </button>
          <button class="mode-btn" :class="{ active: selectedDifficulty === '高级' }" @click="selectedDifficulty = '高级'">
            🌲 {{ isEnglish ? 'Senior' : '高级' }}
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

        <label for="resume-file-upload" class="upload-trigger">
          <span class="upload-text-bold">选择文件</span>
          <span class="upload-sub">支持 .txt / .md / .pdf / .docx，可多选</span>
          <input
            id="resume-file-upload"
            type="file"
            accept=".txt,.md,.pdf,.docx"
            multiple
            class="file-input-hidden"
            @change="onResumeFilesChange"
          />
        </label>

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

    <!-- 头像自定义弹窗 -->
    <div class="modal-overlay" v-if="showAvatarModal" @click.self="showAvatarModal = false">
      <div class="modal-card avatar-modal" :class="isDarkMode ? 'modal-dark' : 'modal-light'">
        <h2 class="modal-title">🎨 {{ isEnglish ? 'Customize Avatar' : '自定义头像' }}</h2>
        <p class="modal-subtitle">{{ isEnglish ? 'Choose emoji/color or upload image, synced to chat & report.' : '选择表情/背景色或上传图片，同步到对话和报告界面。' }}</p>

        <div class="avatar-section">
          <div class="avatar-section-title">{{ isEnglish ? 'My Avatar' : '我的头像' }}</div>
          <div class="avatar-preview-large" :style="avatarStyle(draftUserAvatar)">
            <img v-if="draftUserAvatar.type === 'image'" :src="draftUserAvatar.value" class="avatar-img" />
            <span v-else>{{ draftUserAvatar.value }}</span>
          </div>
          <div class="avatar-preset-grid">
            <button v-for="emoji in userAvatarPresets" :key="emoji" class="avatar-preset-btn"
              :class="{ active: draftUserAvatar.type === 'emoji' && draftUserAvatar.value === emoji }"
              @click="selectPreset('user', emoji)">{{ emoji }}</button>
          </div>
          <div class="avatar-colors">
            <span class="color-label">{{ isEnglish ? 'BG:' : '背景:' }}</span>
            <button v-for="color in avatarColors" :key="color" class="color-dot"
              :style="{ background: color }" :class="{ active: draftUserAvatar.bg === color }"
              @click="selectColor('user', color)"></button>
            <button class="color-dot clear" :class="{ active: !draftUserAvatar.bg }"
              @click="selectColor('user', '')">✕</button>
          </div>
          <label class="upload-avatar-label">
            {{ isEnglish ? 'Upload Image' : '上传图片' }}
            <input type="file" accept="image/*" class="file-input-hidden" @change="e => onAvatarFileChange('user', e)" />
          </label>
        </div>

        <div class="avatar-section">
          <div class="avatar-section-title">{{ isEnglish ? 'AI Interviewer Avatar' : 'AI 面试官头像' }}</div>
          <div class="avatar-preview-large" :style="avatarStyle(draftAiAvatar)">
            <img v-if="draftAiAvatar.type === 'image'" :src="draftAiAvatar.value" class="avatar-img" />
            <span v-else>{{ draftAiAvatar.value || '🤖' }}</span>
          </div>
          <div class="avatar-preset-grid">
            <button v-for="emoji in aiAvatarPresets" :key="emoji" class="avatar-preset-btn"
              :class="{ active: draftAiAvatar.type === 'emoji' && draftAiAvatar.value === emoji }"
              @click="selectPreset('ai', emoji)">{{ emoji }}</button>
          </div>
          <div class="avatar-colors">
            <span class="color-label">{{ isEnglish ? 'BG:' : '背景:' }}</span>
            <button v-for="color in avatarColors" :key="color" class="color-dot"
              :style="{ background: color }" :class="{ active: draftAiAvatar.bg === color }"
              @click="selectColor('ai', color)"></button>
            <button class="color-dot clear" :class="{ active: !draftAiAvatar.bg }"
              @click="selectColor('ai', '')">✕</button>
          </div>
          <label class="upload-avatar-label">
            {{ isEnglish ? 'Upload Image' : '上传图片' }}
            <input type="file" accept="image/*" class="file-input-hidden" @change="e => onAvatarFileChange('ai', e)" />
          </label>
        </div>

        <div class="modal-actions">
          <button class="btn-cancel" @click="showAvatarModal = false">{{ t.cancelBtn }}</button>
          <button class="btn-confirm" @click="saveAvatars">{{ isEnglish ? 'Save' : '保存' }}</button>
        </div>
      </div>
    </div>

    <!-- 登录/注册弹窗 -->
    <div class="modal-overlay" v-if="showAuthModal" @click.self="showAuthModal = false">
      <div class="modal-card" :class="isDarkMode ? 'modal-dark' : 'modal-light'">
        <h2 class="modal-title">{{ authMode === 'login' ? (isEnglish ? 'Welcome Back' : '欢迎回来') : (isEnglish ? 'Create Account' : '创建新账号') }}</h2>
        <p class="modal-subtitle">{{ isEnglish ? 'Login to save and view your interview reports.' : '登录后即可保存并查看你的面试报告历史。' }}</p>

        <div class="auth-form">
          <input v-model="authForm.username" :placeholder="isEnglish ? 'Username' : '请输入用户名'" class="modal-input" />
          <input v-model="authForm.password" type="password" :placeholder="isEnglish ? 'Password' : '请输入密码'" class="modal-input" @keyup.enter="submitAuth" />
          <p v-if="authError" class="auth-error">{{ authError }}</p>
        </div>

        <div class="modal-actions">
          <button class="btn-cancel" @click="showAuthModal = false">{{ isEnglish ? 'Cancel' : '取消' }}</button>
          <button class="btn-confirm" @click="submitAuth">
            {{ authMode === 'login' ? (isEnglish ? 'Login' : '登录') : (isEnglish ? 'Register' : '注册') }}
          </button>
        </div>
        <p class="switch-auth" @click="authMode = authMode === 'login' ? 'register' : 'login'">
          {{ authMode === 'login'
            ? (isEnglish ? "Don't have an account? Register" : '没有账号？点这里去注册')
            : (isEnglish ? 'Already have an account? Login' : '已有账号？点这里去登录') }}
        </p>
      </div>
    </div>

    <!-- 历史报告弹窗 -->
    <div class="modal-overlay" v-if="showHistoryModal" @click.self="showHistoryModal = false">
      <div class="modal-card history-modal" :class="isDarkMode ? 'modal-dark' : 'modal-light'">
        <h2 class="modal-title">📜 {{ t.historyTitle }}</h2>
        <p class="modal-subtitle">{{ currentUser?.username }} {{ t.historySubtitle }}</p>

        <div class="history-list" v-if="historyList.length > 0">
          <div
            class="history-item"
            v-for="item in historyList"
            :key="item.session_id || item.sessionId || item.id"
            @click="viewHistoryReport(item)"
          >
            <div class="history-info">
              <span class="history-job">{{ (item.job_type || item.job) === 'java_backend' ? t.javaTitle : t.webTitle }}</span>
              <div class="history-tags">
                <span class="config-tag" v-if="item.mode">
                  {{ item.mode === 'full_mock'
                    ? (isEnglish ? '🎯 Full Mock' : '🎯 完全模拟')
                    : (isEnglish ? '♾️ Infinite' : '♾️ 无限模式') }}
                </span>
                <span class="config-tag" v-if="item.style">
                  {{ item.style === 'strict'
                    ? (isEnglish ? '😤 Strict' : '😤 严厉')
                    : (isEnglish ? '🙂 Normal' : '🙂 正常') }}
                </span>
                <span class="config-tag" v-if="difficultyLabel(item.difficulty)">
                  🎯 {{ difficultyLabel(item.difficulty) }}
                </span>


                <span class="config-tag" v-if="resolveResumeName(item)">
                  📄 {{ resolveResumeName(item) }}
                </span>


              </div>
              <span class="history-time">{{ item.created_at }}</span>
            </div>

            <div class="history-right">
              <div class="history-score">{{ item.total_score }} <small>{{ t.points }}</small></div>
              <button
                class="report-del-btn"
                :title="isEnglish ? 'Delete' : '删除'"
                @click.stop="deleteHistoryReport(item)"
              >🗑</button>
            </div>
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
const selectedDifficulty = ref('')
const selectedResumeId = ref('')

const resumeList = ref([])
const resumeUploading = ref(false)
const resumeUploadError = ref('')
const showResumeModal = ref(false)

const showHistoryModal = ref(false)
const historyList = ref([])

const currentUser = ref(JSON.parse(localStorage.getItem('current_user') || 'null'))
const showAuthModal = ref(false)
const authMode = ref('login')
const authForm = ref({ username: '', password: '' })
const authError = ref('')

// ===== 头像 =====
const USER_AVATAR_KEY = 'user_avatar'
const AI_AVATAR_KEY = 'ai_avatar'
const loadAvatar = (key, fallback) => {
  try { return JSON.parse(localStorage.getItem(key) || 'null') || fallback } catch { return fallback }
}
// 已登录用户按账号隔离本地缓存，避免同一浏览器多个账号互相覆盖
const scopedKey = (key) => currentUser.value ? `${key}_user_${currentUser.value.id}` : key
const loadLocalAvatars = () => {
  userAvatar.value = loadAvatar(scopedKey(USER_AVATAR_KEY), { type: 'emoji', value: '🙋‍♂️', bg: '' })
  aiAvatar.value = loadAvatar(scopedKey(AI_AVATAR_KEY), { type: 'emoji', value: '', bg: '' })
}
const userAvatar = ref({ type: 'emoji', value: '🙋‍♂️', bg: '' })
const aiAvatar = ref({ type: 'emoji', value: '', bg: '' })
loadLocalAvatars()
const draftUserAvatar = ref({ ...userAvatar.value })
const draftAiAvatar = ref({ ...aiAvatar.value })
const showAvatarModal = ref(false)
const userAvatarPresets = ['🙋‍♂️','👨‍💻','👩‍💻','🧑‍🎓','🐱','🐶','🦊','🐼','🐯','🦁','🐸','👽','🤖']
const aiAvatarPresets = ['🤖','😤','🧑‍💼','👩‍💼','🦉','🧙‍♂️','🐧','🦊','🐼']
const avatarColors = ['#00f2fe','#ff6b6b','#ffd166','#4ecdc4','#a78bfa','#f472b6','#34d399','#94a3b8']
const avatarStyle = (av) => (av && av.bg ? { background: av.bg } : {})

const openAvatarModal = () => {
  draftUserAvatar.value = { ...userAvatar.value }
  draftAiAvatar.value = { ...aiAvatar.value }
  showAvatarModal.value = true
}
const selectPreset = (target, emoji) => {
  if (target === 'user') draftUserAvatar.value = { type: 'emoji', value: emoji, bg: draftUserAvatar.value.bg || '' }
  else draftAiAvatar.value = { type: 'emoji', value: emoji, bg: draftAiAvatar.value.bg || '' }
}
const selectColor = (target, color) => {
  if (target === 'user') draftUserAvatar.value = { ...draftUserAvatar.value, bg: color }
  else draftAiAvatar.value = { ...draftAiAvatar.value, bg: color }
}
const compressImageToDataURL = (file, maxSize = 96) => new Promise((resolve, reject) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    const img = new Image()
    img.onload = () => {
      const canvas = document.createElement('canvas')
      let { width, height } = img
      const scale = Math.min(1, maxSize / Math.max(width, height))
      width = Math.max(1, Math.round(width * scale))
      height = Math.max(1, Math.round(height * scale))
      canvas.width = width; canvas.height = height
      const ctx = canvas.getContext('2d')
      ctx.drawImage(img, 0, 0, width, height)
      resolve(canvas.toDataURL('image/png'))
    }
    img.onerror = reject
    img.src = e.target.result
  }
  reader.onerror = reject
  reader.readAsDataURL(file)
})
const onAvatarFileChange = async (target, e) => {
  const file = e.target.files && e.target.files[0]
  if (!file) return
  try {
    const dataUrl = await compressImageToDataURL(file, 96)
    if (target === 'user') draftUserAvatar.value = { type: 'image', value: dataUrl, bg: '' }
    else draftAiAvatar.value = { type: 'image', value: dataUrl, bg: '' }
  } catch {
    alert(isEnglish.value ? 'Failed to process image' : '图片处理失败')
  } finally {
    e.target.value = ''
  }
}
const saveAvatars = async () => {
  userAvatar.value = { ...draftUserAvatar.value }
  aiAvatar.value = { ...draftAiAvatar.value }
  localStorage.setItem(scopedKey(USER_AVATAR_KEY), JSON.stringify(userAvatar.value))
  localStorage.setItem(scopedKey(AI_AVATAR_KEY), JSON.stringify(aiAvatar.value))
  if (currentUser.value) {
    try {
      await axios.post(`${API_BASE}/api/user/preferences`, {
        user_id: currentUser.value.id,
        user_avatar: userAvatar.value,
        ai_avatar: aiAvatar.value
      })
    } catch (e) {
      console.warn('头像同步到服务端失败:', e)
    }
  }
  showAvatarModal.value = false
}

const RESUME_KEY = 'interview_resumes'
const loadResumes = () => {
  try { resumeList.value = JSON.parse(localStorage.getItem(scopedKey(RESUME_KEY)) || '[]') } catch { resumeList.value = [] }
}
const persistResumes = () => localStorage.setItem(scopedKey(RESUME_KEY), JSON.stringify(resumeList.value))

const loadSharedState = async () => {
  if (!currentUser.value) return
  loadLocalAvatars()
  loadResumes()
  try {
    const [prefRes, resumeRes] = await Promise.all([
      axios.get(`${API_BASE}/api/user/preferences/${currentUser.value.id}`),
      axios.get(`${API_BASE}/api/user/resumes/${currentUser.value.id}`)
    ])
    const defaultUser = { type: 'emoji', value: '🙋‍♂️', bg: '' }
    const defaultAi = { type: 'emoji', value: '', bg: '' }
    const localUser = { ...userAvatar.value }
    const localAi = { ...aiAvatar.value }
    const hasLocalAvatar = JSON.stringify(localUser) !== JSON.stringify(defaultUser) || JSON.stringify(localAi) !== JSON.stringify(defaultAi)
    if (prefRes.data.user_avatar) userAvatar.value = prefRes.data.user_avatar
    if (prefRes.data.ai_avatar) aiAvatar.value = prefRes.data.ai_avatar
    // 老数据迁移：服务端还没有头像设置时，把本机已设置的头像同步上去
    if (!prefRes.data.user_avatar && !prefRes.data.ai_avatar && hasLocalAvatar) {
      await axios.post(`${API_BASE}/api/user/preferences`, {
        user_id: currentUser.value.id, user_avatar: localUser, ai_avatar: localAi
      })
    }
    localStorage.setItem(scopedKey(USER_AVATAR_KEY), JSON.stringify(userAvatar.value))
    localStorage.setItem(scopedKey(AI_AVATAR_KEY), JSON.stringify(aiAvatar.value))

    const localResumes = resumeList.value.slice()
    const remoteResumes = Array.isArray(resumeRes.data.resumes) ? resumeRes.data.resumes : []
    if (!remoteResumes.length && localResumes.length) {
      // 老数据迁移：把浏览器本地简历导入服务端
      await axios.post(`${API_BASE}/api/user/resumes/import`, {
        user_id: currentUser.value.id,
        resumes: localResumes.filter(r => r.id && r.text).map(r => ({
          id: r.id, filename: r.filename || '', text: r.text, created_at: r.created_at || ''
        }))
      })
      resumeList.value = localResumes
    } else {
      resumeList.value = remoteResumes
    }
    persistResumes()
  } catch (e) {
    console.warn('加载账号同步数据失败:', e)
  }
}
onMounted(() => { loadResumes(); loadSharedState() })

const toggleTheme = () => {
  isDarkMode.value = !isDarkMode.value
  router.replace({ query: { ...route.query, theme: isDarkMode.value ? 'dark' : 'light' } })
}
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
      await loadSharedState()
      showAuthModal.value = false
    }
  } catch (e) {
    authError.value = e.response?.data?.detail || (isEnglish.value ? 'Operation failed' : '操作失败，请检查账号密码')
  }
}

const logout = () => {
  currentUser.value = null
  localStorage.removeItem('current_user')
  loadLocalAvatars()
  loadResumes()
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
    configSubtitle: '请选择面试模式、面试官风格与难度',
    modeLabel: '面试模式',
    infiniteMode: '无限模式',
    fullMockMode: '完全模拟面试',
    styleLabel: '面试官风格',
    normalStyle: '正常模式',
    strictStyle: '严厉模式',
    difficultyLabel: '面试难度',
    difficultyAny: '不限',
    selectResumeLabel: '选择简历（可选）',
    noResume: '不使用简历',
    cancelBtn: '取消',
    confirmStart: '开始面试',
    resumeModalTitle: '面试简历管理',
    resumeModalSubtitle: '支持上传多份简历，面试时可选一份',
    uploading: '正在解析简历...',
    noResumeList: '还没有上传简历',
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
    configSubtitle: 'Select mode, interviewer style and difficulty',
    modeLabel: 'Mode',
    infiniteMode: 'Infinite Mode',
    fullMockMode: 'Full Mock Interview',
    styleLabel: 'Interviewer Style',
    normalStyle: 'Normal',
    strictStyle: 'Strict',
    difficultyLabel: 'Difficulty',
    difficultyAny: 'Any',
    selectResumeLabel: 'Select Resume (optional)',
    noResume: 'No resume',
    cancelBtn: 'Cancel',
    confirmStart: 'Start',
    resumeModalTitle: 'Resume Manager',
    resumeModalSubtitle: 'Upload multiple resumes, choose one when interviewing',
    uploading: 'Parsing resume...',
    noResumeList: 'No resume uploaded',
    historySubtitle: "'s report records",
    historyEmpty: 'No history reports yet',
    points: 'pts',
    closeBtn: 'Close'
  }
}
const t = computed(() => (isEnglish.value ? dict.en : dict.zh))

const handleSelectJob = (jobType) => {
  if (!currentUser.value) {
    alert(isEnglish.value ? 'Please login first' : '请先登录或注册账号')
    openAuthModal('login')
    return
  }
  selectedJob.value = jobType
  selectedMode.value = 'infinite'
  selectedStyle.value = localStorage.getItem('interview_style') === 'strict' ? 'strict' : 'normal'
  selectedDifficulty.value = ''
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
      style: selectedStyle.value,
      difficulty: selectedDifficulty.value || 'any'
    }
  })
  showModal.value = false
}

const openResumeModal = () => { resumeUploadError.value = ''; showResumeModal.value = true }
const onResumeFilesChange = async (e) => {
  const files = Array.from(e.target.files || [])
  if (!files.length) return
  resumeUploadError.value = ''
  resumeUploading.value = true
  for (const file of files) {
    try {
      const form = new FormData()
      form.append('file', file)
      if (currentUser.value) form.append('user_id', String(currentUser.value.id))
      const res = await axios.post(`${API_BASE}/api/interview/upload-resume`, form, { headers: { 'Content-Type': 'multipart/form-data' } })
      if (currentUser.value) {
        const remote = await axios.get(`${API_BASE}/api/user/resumes/${currentUser.value.id}`)
        resumeList.value = Array.isArray(remote.data.resumes) ? remote.data.resumes : []
      } else {
        resumeList.value.unshift({ id: res.data.resume_id, filename: file.name, text: res.data.text || '' })
      }
      persistResumes()
    } catch (err) {
      resumeUploadError.value = err.response?.data?.detail || (isEnglish.value ? 'Resume parse failed' : '简历解析失败')
    }
  }
  resumeUploading.value = false
  e.target.value = ''
}
const deleteResume = async (id) => {
  resumeList.value = resumeList.value.filter(r => r.id !== id)
  persistResumes()
  if (currentUser.value) {
    try {
      await axios.delete(`${API_BASE}/api/user/resumes/${currentUser.value.id}/${id}`)
    } catch (e) {
      console.warn('删除服务端简历失败:', e)
    }
  }
}

// ===== 历史报告合并 =====
const REPORT_RECORDS_KEY = 'interview_report_records_v1'
const DELETED_REPORTS_KEY = 'interview_deleted_report_ids'

const getDeletedIds = () => {
  try { return new Set(JSON.parse(localStorage.getItem(DELETED_REPORTS_KEY) || '[]')) } catch { return new Set() }
}

const formatDateTime = (ts) => {
  if (!ts) return ''
  if (typeof ts === 'string') return ts
  const d = new Date(ts)
  const p = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`
}

const difficultyLabel = (value) => {
  const d = String(value || '').trim()
  if (!d || d === 'any') return ''
  if (!isEnglish.value) return d
  return { '初级': 'Junior', '中级': 'Mid', '高级': 'Senior' }[d] || d
}

const parseTimeMs = (ts) => {
  if (!ts) return 0
  if (typeof ts === 'number') return ts
  const s = String(ts).trim()
  if (!s) return 0
  if (/^\d{10,13}$/.test(s)) {
    const n = Number(s)
    return s.length === 10 ? n * 1000 : n
  }
  const t = new Date(s.replace(' ', 'T')).getTime()
  return Number.isNaN(t) ? 0 : t
}

const getRemoteSid = (item) => (
  item.session_id || item.sessionId || item.report?.session_id || item.report?.sessionId || ''
)

const normalizeMsgs = (list) =>
  (Array.isArray(list) ? list : [])
    .filter((m) => m && m.content)
    .map((m) => ({
      role: m.role === 'user' ? 'user' : 'ai',
      content: m.content
    }))



const resolveResumeName = (item) => {
  if (!item) return ''
  const direct =
    item.resumeName ||
    item.resume_filename ||
    item.resumeFilename ||
    item.resume?.filename ||
    item.resume?.name
  if (direct) return direct

  const rid = item.resumeId || item.resume_id || item.resume?.id
  if (rid && Array.isArray(resumeList.value)) {
    const found = resumeList.value.find(
      r => String(r.id || r.resume_id) === String(rid)
    )
    if (found) return found.filename || found.resume_filename || ''
  }
  return ''
}



const buildMergedItem = (remoteItem, localRecord) => {
  const local = localRecord || {}
  const reportObj = remoteItem.report || local.report || null

  const remoteMsgs = normalizeMsgs(remoteItem.messages)
  const localMsgs = normalizeMsgs(local.messages)
  const messages = localMsgs.length >= remoteMsgs.length ? localMsgs : remoteMsgs

  const jobType = remoteItem.job_type || remoteItem.job || local.job || 'java_backend'
  const remoteTimeStr = remoteItem.created_at || ''
  const localTimeStr = local.createdAt ? formatDateTime(local.createdAt) : ''
  const displayTime = remoteTimeStr || localTimeStr || ''
  const sid = getRemoteSid(remoteItem) || local.sessionId || remoteItem.id

  return {
    ...remoteItem,
    id: remoteItem.id || local.backendId || local.sessionId || sid,
    session_id: sid,
    sessionId: local.sessionId || sid,
    job_type: jobType,
    jobLabel: remoteItem.jobLabel || local.jobLabel || '',
    mode: remoteItem.mode || local.mode || '',
    style: remoteItem.style || local.style || '',
    difficulty: remoteItem.difficulty || local.difficulty || '',


    resumeId:
      remoteItem.resume_id ||
      remoteItem.resumeId ||
      local.resumeId ||
      local.resume_id ||
      '',
    resumeName:
      resolveResumeName(remoteItem) ||
      local.resumeName ||
      local.resume_filename ||
      '',


    createdAt: local.createdAt || parseTimeMs(remoteItem.created_at) || Date.now(),
    created_at: displayTime,
    total_score: remoteItem.total_score ?? reportObj?.total_score ?? local.score ?? 0,
    report: reportObj,
    messages
  }
}

const buildLocalOnlyItem = (r) => ({
  id: r.backendId || r.sessionId,
  session_id: r.sessionId,
  sessionId: r.sessionId,
  job_type: r.job,
  jobLabel: r.jobLabel || '',
  mode: r.mode || '',
  style: r.style || '',
  difficulty: r.difficulty || '',


  resumeId: r.resumeId || r.resume_id || '',
  resumeName: resolveResumeName(r) || r.resumeName || r.resume_filename || '',
  
  
  createdAt: r.createdAt || Date.now(),
  created_at: formatDateTime(r.createdAt),
  total_score: r.score ?? r.report?.total_score ?? 0,
  report: r.report,
  messages: normalizeMsgs(r.messages)
})

const openHistoryCard = async () => {
  if (!currentUser.value) {
    alert(isEnglish.value ? 'Please login first' : '请先登录或注册账号')
    openAuthModal('login')
    return
  }

  let remoteReports = []
  try {
    const res = await axios.get(`${API_BASE}/api/reports/${currentUser.value.id}`)
    remoteReports = (res.data?.reports || []).filter(Boolean)
  } catch (e) {
    console.warn('拉取远程报告失败，将只用本地记录:', e)
  }

  let localRecords = []
  try {
    const raw = JSON.parse(localStorage.getItem(REPORT_RECORDS_KEY) || '[]')
    localRecords = Array.isArray(raw) ? raw.filter(Boolean) : []
  } catch { localRecords = [] }

  const dedupMap = new Map()
  localRecords.forEach((r) => {
    const key = String(r.sessionId || r.session_id || r.id || '')
    if (!key) return
    const old = dedupMap.get(key)
    if (!old || (r.createdAt || 0) >= (old.createdAt || 0)) dedupMap.set(key, r)
  })
  localRecords = Array.from(dedupMap.values())
  localStorage.setItem(REPORT_RECORDS_KEY, JSON.stringify(localRecords))

  const localPool = localRecords.slice()
  const usedLocalKeys = new Set()

  const findLocalForRemote = (item) => {
    const remoteSid = getRemoteSid(item)
    if (remoteSid) {
      const idx = localPool.findIndex(
        r => !usedLocalKeys.has(String(r.sessionId)) && String(r.sessionId) === String(remoteSid)
      )
      if (idx >= 0) {
        const r = localPool[idx]
        usedLocalKeys.add(String(r.sessionId))
        return r
      }
    }
    if (item.id) {
      const idx = localPool.findIndex(
        r => !usedLocalKeys.has(String(r.sessionId)) && r.backendId && String(r.backendId) === String(item.id)
      )
      if (idx >= 0) {
        const r = localPool[idx]
        usedLocalKeys.add(String(r.sessionId))
        return r
      }
    }

    const remoteJob = item.job_type || item.job
    const remoteScore = item.total_score ?? item.report?.total_score
    const remoteTime = parseTimeMs(item.created_at || item.createdAt)
    let best = null
    let bestDiff = Infinity

    localPool.forEach((r) => {
      const key = String(r.sessionId || '')
      if (!key || usedLocalKeys.has(key)) return
      if (remoteJob && r.job && String(r.job) !== String(remoteJob)) return
      if (remoteScore != null && r.score != null && Number(r.score) !== Number(remoteScore)) return
      const rTime = Number(r.createdAt || 0)
      if (remoteTime && rTime) {
        const diff = Math.abs(rTime - remoteTime)
        if (diff <= 12 * 60 * 60 * 1000 && diff < bestDiff) {
          bestDiff = diff
          best = r
        }
      }
    })

    if (best) {
      usedLocalKeys.add(String(best.sessionId))
      return best
    }
    return null
  }

  const merged = new Map()

  remoteReports.forEach((item) => {
    if (!item) return
    const sid = getRemoteSid(item) || item.id
    if (!sid) return
    const key = String(sid)
    if (merged.has(key)) return
    merged.set(key, buildMergedItem(item, findLocalForRemote(item)))
  })

  localRecords.forEach((r) => {
    const sid = String(r.sessionId || '')
    if (!sid || usedLocalKeys.has(sid) || merged.has(sid)) return
    merged.set(sid, buildLocalOnlyItem(r))
  })

  const deletedIds = getDeletedIds()
  const list = Array.from(merged.values()).filter(
    item => !deletedIds.has(String(item.session_id || item.sessionId || item.id || ''))
  )
  list.sort((a, b) => parseTimeMs(b.created_at) - parseTimeMs(a.created_at))
  historyList.value = list
  showHistoryModal.value = true
}

const viewHistoryReport = async (item) => {
  const sid = item.session_id || item.sessionId || item.id
  const rawReport = item.report && typeof item.report === 'object' ? item.report : null
  const reportObj = rawReport || {
    total_score: item.total_score ?? 0,
    dimensions: item.dimensions || { technical_accuracy: 0, knowledge_depth: 0, logic: 0, job_matching: 0 },
    highlights: item.highlights || [],
    weaknesses: item.weaknesses || [],
    suggestions: item.suggestions || []
  }

  let messages = normalizeMsgs(item.messages)
  if (!messages.length) {
    try {
      const localRecords = JSON.parse(localStorage.getItem(REPORT_RECORDS_KEY) || '[]')
      const found = localRecords.find(r => String(r.sessionId) === String(sid))
      if (found) messages = normalizeMsgs(found.messages)
    } catch {}
  }
  // 换端登录时本地没有对话记录，回源到服务端会话消息
  if (!messages.length && sid) {
    try {
      const res = await axios.get(`${API_BASE}/api/interview/messages`, { params: { session_id: sid } })
      messages = normalizeMsgs(res.data?.messages)
    } catch (e) {
      console.warn('拉取远程对话记录失败:', e)
    }
  }

  localStorage.setItem('interview_report', JSON.stringify(reportObj))
  localStorage.setItem('interview_report_session', JSON.stringify({
    sessionId: sid,
    job: item.job_type || item.job,
    jobLabel: item.jobLabel || '',
    mode: item.mode || '',
    style: item.style || '',
    difficulty: item.difficulty || '',


    resumeId: item.resumeId || item.resume_id || '',
    resumeName: resolveResumeName(item),

    
    messages,
    report: reportObj,
    createdAt: item.createdAt || item.created_at || Date.now()
  }))

  showHistoryModal.value = false
  router.push({ path: '/report', query: { theme: isDarkMode.value ? 'dark' : 'light', lang: isEnglish.value ? 'en' : 'zh' } })
}

const deleteHistoryReport = async (item) => {
  const rawSid = item.session_id || item.sessionId || item.id
  const sid = rawSid != null ? String(rawSid) : ''
  const ok = confirm(isEnglish.value ? 'Delete this report?' : '确定删除这份历史报告吗？')
  if (!ok) return

  historyList.value = historyList.value.filter(
    x => String(x.session_id || x.sessionId || x.id || '') !== sid
  )

  const deletedIds = getDeletedIds()
  deletedIds.add(sid)
  localStorage.setItem(DELETED_REPORTS_KEY, JSON.stringify(Array.from(deletedIds)))

  try {
    const records = JSON.parse(localStorage.getItem(REPORT_RECORDS_KEY) || '[]')
    localStorage.setItem(REPORT_RECORDS_KEY, JSON.stringify(records.filter(r => String(r.sessionId || '') !== sid)))
  } catch {}

  try {
    if (item.id) await axios.delete(`${API_BASE}/api/reports/${item.id}`)
  } catch {}
}
</script>

<style scoped>
.home-wrapper{width:100vw;height:100vh;display:flex;justify-content:center;align-items:center;margin:0;padding:0;overflow:hidden;position:relative;transition:background .8s ease}
.theme-dark{background:radial-gradient(ellipse at bottom,#1B2735 0%,#090A0F 100%)}
.theme-light{background:linear-gradient(135deg,#FFDEE9 0%,#B5FFFC 100%)}
.path-container{position:absolute;top:0;left:0;width:100%;height:100%;z-index:1;pointer-events:none;overflow:hidden}
.road{position:absolute;bottom:-20vh;right:-20vw;width:150vw;height:120px;background:#FFD166;transform:rotate(-35deg);transform-origin:bottom right;box-shadow:0 10px 30px rgba(255,209,102,.4)}
.road-line{position:absolute;top:50%;left:0;width:100%;height:6px;background:repeating-linear-gradient(to right,#fff 0,#fff 30px,transparent 30px,transparent 60px);transform:translateY(-50%);opacity:.9}
.offer-letter{position:absolute;top:15%;left:10%;background:#fff;padding:20px 30px;border-radius:16px;display:flex;align-items:center;gap:15px;box-shadow:0 15px 35px rgba(0,0,0,.1),0 0 0 4px #FFD166;animation:float-letter 3s ease-in-out infinite alternate}
.envelope-icon{font-size:40px}.letter-content{display:flex;flex-direction:column}.letter-content .title{font-size:20px;font-weight:900;color:#FF6B6B}.letter-content .sub{font-size:12px;color:#888;letter-spacing:1px}
@keyframes float-letter{0%{transform:translateY(0) rotate(-2deg)}100%{transform:translateY(-20px) rotate(2deg)}}
.stars-container{position:absolute;top:0;left:0;width:100vw;height:100vh;overflow:hidden;z-index:0;pointer-events:none}
.stars-container::before,.stars-container::after{content:"";position:absolute;top:0;left:0;width:100vw;height:200vh;background-image:radial-gradient(2px 2px at 20px 30px,#eee,rgba(0,0,0,0)),radial-gradient(2px 2px at 40px 70px,#fff,rgba(0,0,0,0)),radial-gradient(2px 2px at 50px 160px,#ddd,rgba(0,0,0,0)),radial-gradient(2px 2px at 90px 40px,#fff,rgba(0,0,0,0)),radial-gradient(2px 2px at 130px 80px,#fff,rgba(0,0,0,0)),radial-gradient(2px 2px at 160px 120px,#ddd,rgba(0,0,0,0));background-repeat:repeat;background-size:250px 250px;animation:stars-animation 120s linear infinite;opacity:.8}
.stars-container::after{background-size:400px 400px;animation:stars-animation 180s linear infinite;opacity:.5}
@keyframes stars-animation{0%{transform:translateY(0)}100%{transform:translateY(-50%)}}
.planets-container{position:absolute;top:0;left:0;width:100%;height:100%;z-index:1;pointer-events:none;overflow:hidden}
.planet{position:absolute;border-radius:50%}
.planet-purple{width:200px;height:200px;bottom:-50px;left:-50px;background:radial-gradient(circle at 30% 30%,#6a11cb 0%,#2575fc 100%);box-shadow:inset -20px -20px 40px rgba(0,0,0,.6),0 0 50px rgba(37,117,252,.3);animation:float 12s ease-in-out infinite}
.planet-purple .ring{position:absolute;top:50%;left:50%;width:340px;height:80px;transform:translate(-50%,-50%) rotate(-20deg);border-radius:50%;border:15px solid rgba(180,200,255,.2);border-top:15px solid rgba(180,200,255,.6)}
.planet-pink{width:100px;height:100px;top:40%;right:8%;background:radial-gradient(circle at 30% 30%,#ff9a9e 0%,#fecfef 100%);box-shadow:inset -10px -10px 20px rgba(0,0,0,.4),0 0 40px rgba(255,154,158,.5);animation:float 8s ease-in-out infinite alternate}
.planet-dark{width:60px;height:60px;top:15%;left:15%;background:radial-gradient(circle at 30% 30%,#4b6cb7 0%,#182848 100%);box-shadow:inset -5px -5px 15px rgba(0,0,0,.8),0 0 20px rgba(75,108,183,.3);animation:float 15s ease-in-out infinite}
@keyframes float{0%{transform:translateY(0)}50%{transform:translateY(-20px)}100%{transform:translateY(0)}}
.hanging-stars{position:absolute;top:0;left:0;width:100%;height:100%;z-index:2;pointer-events:none}
.hanging-item{position:absolute;top:0;display:flex;flex-direction:column;align-items:center;transform-origin:top center;animation:swing 4s ease-in-out infinite alternate}
.item-1{left:10vw;animation-delay:0s}.item-2{left:85vw;animation-delay:1s}.item-3{left:25vw;animation-delay:2s}.item-4{left:75vw;animation-delay:.5s}
.thread{width:2px;background:linear-gradient(to bottom,rgba(255,255,255,.8),rgba(255,235,150,.2));box-shadow:0 0 5px rgba(255,235,150,.5)}
.item-1 .thread{height:15vh}.item-2 .thread{height:25vh}.item-3 .thread{height:10vh}.item-4 .thread{height:30vh}
.star-glow{color:#FFF5B8;font-size:24px;margin-top:-5px;text-shadow:0 0 10px #FFD166,0 0 20px #FFD166;animation:twinkle 2s ease-in-out infinite alternate}
.item-2 .star-glow,.item-4 .star-glow{font-size:18px}.item-3 .star-glow{font-size:30px}
@keyframes swing{0%{transform:rotate(-8deg)}100%{transform:rotate(8deg)}}
@keyframes twinkle{0%{opacity:.6;transform:scale(.9)}100%{opacity:1;transform:scale(1.1)}}
.top-controls{position:absolute;top:25px;right:30px;display:flex;gap:10px;z-index:10;flex-wrap:wrap;justify-content:flex-end;max-width:70vw}
.ctrl-btn{padding:10px 16px;border-radius:30px;cursor:pointer;font-weight:bold;font-size:13px;transition:all .3s ease;box-shadow:0 4px 15px rgba(0,0,0,.1);display:flex;align-items:center;gap:6px}
.theme-dark .ctrl-btn{background:rgba(255,255,255,.1);color:#fff;border:1px solid rgba(255,255,255,.2)}
.theme-dark .ctrl-btn:hover{background:rgba(255,255,255,.2);box-shadow:0 0 15px rgba(255,255,255,.3)}
.theme-light .ctrl-btn{background:#fff;color:#FF6B6B;border:none}
.theme-light .ctrl-btn:hover{background:#FF6B6B;color:#fff;box-shadow:0 4px 15px rgba(255,107,107,.4)}
.top-avatar{width:24px;height:24px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;overflow:hidden;background:rgba(255,255,255,.2);font-size:14px}
.avatar-img{width:100%;height:100%;object-fit:cover;border-radius:50%;display:block}
.content-box{position:relative;z-index:3;text-align:center;display:flex;flex-direction:column;align-items:center}
.main-title{font-size:44px;font-weight:900;margin-bottom:8px}
.theme-dark .main-title{background:linear-gradient(45deg,#00f2fe,#4facfe,#ff0844);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.theme-light .main-title{background:linear-gradient(45deg,#FF6B6B,#4ECDC4);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.sub-title{font-size:16px;margin-bottom:30px;letter-spacing:1px}
.theme-dark .sub-title{color:#a0aab5}.theme-light .sub-title{color:#666}
.cards-container{display:flex;gap:30px;justify-content:center}.extra-cards{margin-top:22px}
.role-card{width:300px;padding:28px 24px;border-radius:22px;cursor:pointer;display:flex;flex-direction:column;align-items:center;transition:all .4s cubic-bezier(.175,.885,.32,1.275)}
.role-card:hover{transform:translateY(-10px) scale(1.03)}
.theme-dark .role-card{background:rgba(255,255,255,.05);backdrop-filter:blur(15px);border:1px solid rgba(0,242,254,.2);box-shadow:0 12px 30px rgba(0,0,0,.4)}
.theme-light .role-card{background:rgba(255,255,255,.88);border:2px solid #FFD166;box-shadow:0 12px 30px rgba(0,0,0,.08)}
.theme-dark .card-web{border-color:rgba(255,8,68,.3)}
.theme-light .card-web,.theme-light .card-resume,.theme-light .card-history{border-color:#4ECDC4}
.theme-dark .card-resume,.theme-dark .card-history{border-color:rgba(255,255,255,.15)}
.role-card h2{font-size:20px;margin:0 0 10px 0}.theme-dark .role-card h2{color:#fff}.theme-light .role-card h2{color:#2D3436}
.role-card p{font-size:13px;line-height:1.5;margin-bottom:16px;flex:1}.theme-dark .role-card p{color:#a0aab5}.theme-light .role-card p{color:#666}
.icon{font-size:42px;margin-bottom:12px}.btn-arrow{font-weight:bold;font-size:14px;padding:8px 18px;border-radius:24px;background:rgba(255,255,255,.1)}
.theme-dark .btn-arrow{color:#fff}.theme-light .btn-arrow{background:#f0f0f0;color:#555}
.modal-overlay{position:fixed;top:0;left:0;width:100vw;height:100vh;background:rgba(0,0,0,.45);backdrop-filter:blur(5px);display:flex;justify-content:center;align-items:center;z-index:100}
.modal-card{width:420px;padding:28px;border-radius:24px;text-align:center;animation:modal-pop .3s;max-height:90vh;overflow-y:auto}
@keyframes modal-pop{0%{transform:scale(.85);opacity:0}100%{transform:scale(1);opacity:1}}
.modal-light{background:#fff;box-shadow:0 20px 40px rgba(0,0,0,.12),0 0 0 4px #FFD166}.modal-light .modal-title{color:#2D3436}.modal-light .modal-subtitle{color:#888}
.modal-dark{background:rgba(27,39,53,.96);border:1px solid rgba(0,242,254,.3);box-shadow:0 20px 40px rgba(0,0,0,.6)}.modal-dark .modal-title{color:#fff}.modal-dark .modal-subtitle{color:#a0aab5}
.modal-title{font-size:21px;margin:0 0 6px;font-weight:bold}.modal-subtitle{font-size:13px;margin-bottom:16px}
.config-label{text-align:left;font-size:13px;font-weight:bold;margin:14px 0 8px;opacity:.85}
.mode-options{display:flex;gap:12px;margin-bottom:8px}.difficulty-options{flex-wrap:wrap}
.mode-btn{flex:1;padding:12px 8px;border-radius:14px;cursor:pointer;font-size:14px;font-weight:bold;border:2px solid transparent;background:rgba(255,255,255,.08);color:inherit;transition:all .2s}
.modal-light .mode-btn{background:#f4f7f6;color:#333}
.mode-btn.active{border-color:#00f2fe;background:rgba(0,242,254,.12);color:#00f2fe}
.modal-light .mode-btn.active{border-color:#FFD166;background:#FFF5B8;color:#d68a00}
.modal-select{width:100%;padding:10px 12px;border-radius:12px;border:1px solid rgba(150,150,150,.35);background:rgba(255,255,255,.08);color:inherit;font-size:14px;outline:none;margin-bottom:16px}
.modal-light .modal-select{background:#f4f7f6;color:#333}
.modal-actions{display:flex;gap:12px;margin-top:10px}
.modal-actions button{flex:1;padding:12px;border-radius:26px;border:none;font-size:14px;font-weight:bold;cursor:pointer}
.btn-cancel{background:#f0f0f0;color:#666}.modal-dark .btn-cancel{background:rgba(255,255,255,.1);color:#ccc}
.btn-confirm{background:#FF6B6B;color:#fff}.modal-dark .btn-confirm{background:#00f2fe;color:#000}
.file-input-hidden{display:none}
/* 简历 */
.resume-modal{width:460px;background:rgba(27,39,53,.98);border:1px solid rgba(0,242,254,.35);box-shadow:0 20px 50px rgba(0,0,0,.65),0 0 25px rgba(0,242,254,.12);color:#fff}
.resume-modal .modal-title{color:#fff}.resume-modal .modal-subtitle{color:rgba(255,255,255,.78)}
.upload-trigger{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;width:100%;padding:20px 16px;margin:14px 0;border-radius:16px;background:rgba(0,242,254,.08);border:1px dashed rgba(0,242,254,.45);cursor:pointer;box-sizing:border-box;transition:all .25s ease}
.upload-trigger:hover{background:rgba(0,242,254,.15);border-color:#00f2fe;box-shadow:0 0 18px rgba(0,242,254,.22)}
.upload-text-bold{font-size:16px;font-weight:800;color:#fff;padding-bottom:3px;border-bottom:2px solid rgba(255,255,255,.9)}
.upload-sub{font-size:12px;color:rgba(255,255,255,.72)}
.resume-status{font-size:12px;text-align:left;margin-bottom:6px}.resume-status.err{color:#ff6b6b}
.resume-modal .resume-list{max-height:240px;overflow-y:auto;display:flex;flex-direction:column;gap:10px;text-align:left;margin-top:8px}
.resume-modal .empty-history{color:rgba(255,255,255,.88);background:rgba(255,255,255,.05);border:1px dashed rgba(255,255,255,.22);border-radius:14px;padding:26px 16px;text-align:center;font-size:14px}
.resume-item{display:flex;justify-content:space-between;align-items:center;padding:10px 12px;border-radius:12px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12)}
.resume-name{font-size:14px;font-weight:bold}.resume-preview{font-size:12px;opacity:.72;margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:260px}
.del-btn{background:transparent;border:none;cursor:pointer;font-size:15px;opacity:.75;color:#fff}
.theme-light .resume-modal{background:linear-gradient(180deg,#fff 0%,#fffdf7 100%);border:2px solid #FFD166;box-shadow:0 20px 45px rgba(0,0,0,.12),0 0 0 4px rgba(255,209,102,.35);color:#2D3436}
.theme-light .resume-modal .modal-title{color:#2D3436}.theme-light .resume-modal .modal-subtitle{color:#777}
.theme-light .resume-modal .upload-trigger{background:#FFF5B8;border:1.5px dashed #FFD166}
.theme-light .resume-modal .upload-text-bold{color:#2D3436;border-bottom-color:#FF6B6B}
.theme-light .resume-modal .upload-sub{color:#7a6a45}
.theme-light .resume-modal .empty-history{color:#555;background:#f4f7f6;border:1.5px dashed #b2dfdb}
.theme-light .resume-modal .resume-item{background:#f4f7f6;border:1px solid #e2ebe8;color:#2D3436}
.theme-light .resume-modal .resume-name{color:#2D3436}.theme-light .resume-modal .resume-preview{color:#666}
.theme-light .resume-modal .resume-status{color:#2D3436}.theme-light .resume-modal .resume-status.err{color:#ff4d4f}
.theme-light .resume-modal .del-btn{color:#666}.theme-light .resume-modal .btn-cancel{background:#f0f0f0;color:#555;border:1px solid #e2e2e2}
/* 头像弹窗 */
.avatar-modal{width:480px}
.avatar-section{margin-bottom:18px;padding:14px;border-radius:16px;background:rgba(255,255,255,.06)}
.modal-light .avatar-section{background:#f8fafc}
.avatar-section-title{font-size:14px;font-weight:bold;margin-bottom:10px;text-align:left}
.avatar-preview-large{width:72px;height:72px;border-radius:50%;margin:0 auto 10px;display:flex;align-items:center;justify-content:center;font-size:36px;overflow:hidden;background:rgba(255,255,255,.15);box-shadow:0 4px 15px rgba(0,0,0,.2)}
.avatar-preset-grid{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin-bottom:10px}
.avatar-preset-btn{width:36px;height:36px;border-radius:50%;border:2px solid transparent;background:rgba(255,255,255,.1);cursor:pointer;font-size:18px;display:flex;align-items:center;justify-content:center}
.modal-light .avatar-preset-btn{background:#f4f7f6}
.avatar-preset-btn.active{border-color:#00f2fe;box-shadow:0 0 10px rgba(0,242,254,.4)}
.avatar-colors{display:flex;align-items:center;gap:8px;justify-content:center;margin-bottom:10px}
.color-label{font-size:12px;opacity:.75}
.color-dot{width:22px;height:22px;border-radius:50%;border:2px solid transparent;cursor:pointer}
.color-dot.active{border-color:#fff;box-shadow:0 0 0 2px #00f2fe}
.color-dot.clear{background:transparent;border:1px dashed rgba(150,150,150,.7);color:inherit;font-size:10px;display:flex;align-items:center;justify-content:center}
.upload-avatar-label{display:inline-block;padding:8px 14px;border-radius:20px;cursor:pointer;font-size:13px;font-weight:bold;background:rgba(0,242,254,.15);color:#00f2fe;border:1px solid rgba(0,242,254,.35)}
.modal-light .upload-avatar-label{background:#FFF5B8;color:#d68a00;border-color:#FFD166}
/* 历史 */
.history-modal{width:460px;max-height:80vh;display:flex;flex-direction:column}
.history-list{flex:1;overflow-y:auto;display:flex;flex-direction:column;gap:10px;max-height:45vh}
.history-item{display:flex;justify-content:space-between;align-items:center;padding:12px 16px;border-radius:12px;cursor:pointer;text-align:left;background:rgba(255,255,255,.06)}
.theme-light .history-item{background:#f4f7f6}
.history-info{display:flex;flex-direction:column;gap:4px}.history-job{font-weight:bold;font-size:14px}.history-time{font-size:12px;opacity:.65}
.history-score{font-size:22px;font-weight:900;color:#00f2fe}.theme-light .history-score{color:#409EFF}
.history-empty{padding:26px 0;opacity:.7;font-size:14px}
.history-right{display:flex;align-items:center;gap:10px}
.report-del-btn{background:transparent;border:none;cursor:pointer;font-size:15px;opacity:.55;padding:4px}
.history-tags{display:flex;flex-wrap:wrap;gap:6px;margin:2px 0}
.config-tag{font-size:11px;padding:2px 8px;border-radius:10px;background:rgba(0,242,254,.12);color:#00f2fe;white-space:nowrap}
.theme-light .config-tag{background:#fff5b8;color:#d68a00}

.auth-form{display:flex;flex-direction:column;gap:14px;margin-bottom:18px}
.modal-input{padding:12px 16px;border-radius:12px;border:1px solid rgba(150,150,150,.35);font-size:14px;text-align:center;outline:none;background:rgba(255,255,255,.08);color:inherit}
.modal-light .modal-input{background:#f4f7f6;color:#333}
.auth-error{color:#ff4d4f;font-size:12px;margin:0}
.switch-auth{margin-top:14px;font-size:12px;cursor:pointer;text-decoration:underline;opacity:.8}
</style>