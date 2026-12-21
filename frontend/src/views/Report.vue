<template>
  <div
    ref="wrapperRef"
    :class="['report-wrapper', isDarkMode ? 'theme-dark' : 'theme-light']"
    @scroll="onReportScroll"
  >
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
      <button class="ctrl-btn" @click="toggleLang">{{ isEnglish ? '中' : 'EN' }}</button>
      <button class="ctrl-btn" @click="toggleTheme">
        {{ isDarkMode ? (isEnglish ? '☀️ Light' : '☀️ 切换多巴胺风') : (isEnglish ? '🌙 Dark' : '🌙 切换星空风') }}
      </button>
    </div>

    <!-- 悬浮回顶/回底按钮 -->
    <div class="float-btns">
      <button
        v-show="showTopBtn"
        class="float-btn"
        :title="isEnglish ? 'Back to top' : '回到顶部'"
        @click="scrollToTop"
      >⬆️</button>
      <button
        v-show="showBottomBtn"
        class="float-btn"
        :title="isEnglish ? 'Scroll to bottom' : '回到底部'"
        @click="scrollToBottom"
      >⬇️</button>
    </div>

    <div class="report-container" v-if="report">
      <h1 class="report-title">{{ t.title }}</h1>

      <div class="report-config-bar" v-if="sessionMeta">
        <span class="config-pill" v-if="sessionMeta.jobLabel || sessionMeta.job">
          {{ isEnglish
            ? (sessionMeta.job === 'java_backend' ? 'Java Backend Engineer' : 'Web Frontend Engineer')
            : (sessionMeta.jobLabel || (sessionMeta.job === 'java_backend' ? 'Java 后端工程师' : 'Web 前端工程师')) }}
        </span>
        <span class="config-pill" v-if="sessionMeta.mode">
          {{ sessionMeta.mode === 'full_mock' ? (isEnglish ? '🎯 Full Mock' : '🎯 完全模拟面试') : (isEnglish ? '♾️ Infinite' : '♾️ 无限模式') }}
        </span>
        <span class="config-pill" v-if="sessionMeta.style">
          {{ sessionMeta.style === 'strict' ? (isEnglish ? '😤 Strict' : '😤 严厉模式') : (isEnglish ? '🙂 Normal' : '🙂 正常模式') }}
        </span>
        <span class="config-pill" v-if="difficultyLabel">🎯 {{ difficultyLabel }}</span>
        
        
        <span class="config-pill" v-if="sessionMeta.resumeName || sessionMeta.resume_filename">
          📄 {{ sessionMeta.resumeName || sessionMeta.resume_filename }}
        </span>
        
        
        <span class="config-pill" v-if="sessionMeta.createdAt">🕒 {{ formatMetaTime(sessionMeta.createdAt) }}</span>
      </div>

      <!-- 顶部：左雷达图 + 右上 4 维度 + 右下总分 -->
      <div class="top-radar-section">
        <div id="radar-chart" class="chart-box"></div>
        <div class="dimensions-grid">
          <div class="dim-card"><span class="dim-val">{{ report.dimensions.technical_accuracy ?? 0 }}</span><span class="dim-name">{{ isEnglish ? 'Technical Accuracy' : '技术正确性' }}</span></div>
          <div class="dim-card"><span class="dim-val">{{ report.dimensions.knowledge_depth ?? 0 }}</span><span class="dim-name">{{ isEnglish ? 'Knowledge Depth' : '知识深度' }}</span></div>
          <div class="dim-card"><span class="dim-val">{{ report.dimensions.logic ?? 0 }}</span><span class="dim-name">{{ isEnglish ? 'Logical Rigor' : '逻辑严谨性' }}</span></div>
          <div class="dim-card"><span class="dim-val">{{ report.dimensions.job_matching ?? 0 }}</span><span class="dim-name">{{ isEnglish ? 'Job Matching' : '岗位匹配度' }}</span></div>
        </div>
        <div class="total-score-bar">
          <span class="total-label">{{ t.totalScore }}</span>
          <span class="total-num">{{ report.total_score }}</span>
          <span class="total-unit">{{ isEnglish ? 'pts' : '分' }}</span>
        </div>
      </div>

      <div class="details">
        <div class="section highlight"><h3>✨ {{ t.highlights }}</h3><ul><li v-for="item in report.highlights" :key="item">{{ item }}</li></ul></div>
        <div class="section weakness"><h3>⚠️ {{ t.weaknesses }}</h3><ul><li v-for="item in report.weaknesses" :key="item">{{ item }}</li></ul></div>
        <div class="section suggestion"><h3>💡 {{ t.suggestions }}</h3><ul><li v-for="item in report.suggestions" :key="item">{{ item }}</li></ul></div>

        <div class="section chat-history" v-if="chatMessages.length > 0">
          <h3>💬 {{ isEnglish ? 'Interview Conversation' : '本次面试对话记录' }}</h3>
          <div class="chat-list">
            <div v-for="(msg, idx) in chatMessages" :key="idx" :class="['chat-row', msg.role]">
              <div class="chat-avatar" :style="avatarStyle(msg.role === 'user' ? userAvatar : aiAvatar)">
                <img v-if="(msg.role === 'user' ? userAvatar : aiAvatar).type === 'image'"
                  :src="(msg.role === 'user' ? userAvatar : aiAvatar).value" class="avatar-img" />
                <span v-else>{{ msg.role === 'user' ? userAvatar.value : getAiAvatarValue(aiAvatar) }}</span>
              </div>
              <div class="chat-content">
                <div class="chat-role">{{ msg.role === 'user' ? (isEnglish ? 'Me' : '我') : (isEnglish ? 'Interviewer' : '面试官') }}</div>
                <div class="chat-text">{{ msg.content }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="actions"><button class="retry-btn" @click="goHome">{{ t.retryBtn }}</button></div>
    </div>

    <div class="empty-state" v-else>
      <p>{{ t.noData }}</p>
      <button class="retry-btn" @click="goHome">{{ t.retryBtn }}</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import * as echarts from 'echarts'

const route = useRoute()
const router = useRouter()
const report = ref(null)
let myChart = null
const chatMessages = ref([])
const sessionMeta = ref(null)

const wrapperRef = ref(null)
const showTopBtn = ref(false)
const showBottomBtn = ref(false)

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
  } catch (e) {
    console.warn('加载远程头像失败:', e)
  }
}
const avatarStyle = (av) => (av && av.bg ? { background: av.bg } : {})
const getAiAvatarValue = (av) => (av && av.value ? av.value : (sessionMeta.value?.style === 'strict' ? '😤' : '🤖'))

const normalizeMessages = (list) =>
  (Array.isArray(list) ? list : [])
    .filter((m) => m && m.content)
    .map((m) => ({ role: m.role === 'user' ? 'user' : 'ai', content: m.content }))

const formatMetaTime = (ts) => {
  if (!ts) return ''
  if (typeof ts === 'string') return ts
  const d = new Date(ts)
  const p = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`
}

const isDarkMode = ref(route.query.theme !== 'light')
const isEnglish = ref(route.query.lang === 'en')

const dict = {
  zh: { title: '面试评估报告', totalScore: '总分', highlights: '个人亮点', weaknesses: '待改进项', suggestions: '改进建议', retryBtn: '再测一次', noData: '未找到报告数据，请重新面试。' },
  en: { title: 'Interview Report', totalScore: 'Total Score', highlights: 'Highlights', weaknesses: 'Weaknesses', suggestions: 'Suggestions', retryBtn: 'Test Again', noData: 'No report data found. Please try again.' }
}
const t = computed(() => (isEnglish.value ? dict.en : dict.zh))

const difficultyLabel = computed(() => {
  const d = sessionMeta.value?.difficulty
  if (!d || d === 'any') return ''
  if (!isEnglish.value) return d
  return { '初级': 'Junior', '中级': 'Mid', '高级': 'Senior' }[d] || d
})

const toggleTheme = () => {
  isDarkMode.value = !isDarkMode.value
  router.replace({ query: { ...route.query, theme: isDarkMode.value ? 'dark' : 'light' } })
  setTimeout(() => initChart(), 100)
}
const toggleLang = () => {
  isEnglish.value = !isEnglish.value
  router.replace({ query: { ...route.query, lang: isEnglish.value ? 'en' : 'zh' } })
  setTimeout(() => initChart(), 100)
}

const onReportScroll = () => {
  const el = wrapperRef.value
  if (!el) return
  showTopBtn.value = el.scrollTop > 200
  showBottomBtn.value = el.scrollHeight - el.scrollTop - el.clientHeight > 200
}
const scrollToTop = () => {
  const el = wrapperRef.value
  if (el) el.scrollTo({ top: 0, behavior: 'smooth' })
}
const scrollToBottom = () => {
  const el = wrapperRef.value
  if (el) el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' })
}

onMounted(async () => {
  loadRemoteAvatars()
  const dataStr = localStorage.getItem('interview_report')
  const sessionStr = localStorage.getItem('interview_report_session')
  if (sessionStr) {
    try {
      const session = JSON.parse(sessionStr)
      chatMessages.value = normalizeMessages(session.messages)
      sessionMeta.value = session

      
      sessionMeta.value = {
        ...session,
        resumeName: session.resumeName || session.resume_filename || '',
        resumeId: session.resumeId || session.resume_id || ''
      }


      if (session.userAvatar) userAvatar.value = session.userAvatar
      if (session.aiAvatar) aiAvatar.value = session.aiAvatar
      // 换端登录后本地无对话记录时，从服务端按会话 ID 拉取
      if (!chatMessages.value.length) {
        const sid = session.sessionId || session.session_id || session.id
        if (sid) {
          try {
            const res = await axios.get('/api/interview/messages', { params: { session_id: sid } })
            chatMessages.value = normalizeMessages(res.data?.messages)
          } catch (e) {
            console.warn('拉取远程对话记录失败:', e)
          }
        }
      }
    } catch { chatMessages.value = [] }
  }
  if (dataStr) {
    try {
      const parsed = JSON.parse(dataStr) || {}
      report.value = {
        ...parsed,
        total_score: parsed.total_score ?? 0,
        dimensions: {
          technical_accuracy: parsed.dimensions?.technical_accuracy ?? 0,
          knowledge_depth: parsed.dimensions?.knowledge_depth ?? 0,
          logic: parsed.dimensions?.logic ?? 0,
          job_matching: parsed.dimensions?.job_matching ?? 0
        },
        highlights: Array.isArray(parsed.highlights) ? parsed.highlights : [],
        weaknesses: Array.isArray(parsed.weaknesses) ? parsed.weaknesses : [],
        suggestions: Array.isArray(parsed.suggestions) ? parsed.suggestions : []
      }
      nextTick(() => {
        setTimeout(() => initChart(), 100)
        onReportScroll()
      })
    } catch (e) { console.error('报告解析失败', e) }
  }
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  if (myChart) myChart.dispose()
})

const handleResize = () => { if (myChart) myChart.resize() }

const initChart = () => {
  const chartDom = document.getElementById('radar-chart')
  if (!chartDom || !report.value) return
  if (myChart) myChart.dispose()
  myChart = echarts.init(chartDom)

  // 星空风白色，多巴胺风黑色
  const textColor = isDarkMode.value ? '#ffffff' : '#000000'
  const lineColor = isDarkMode.value ? '#00f2fe' : '#409EFF'
  const areaColor = isDarkMode.value ? 'rgba(0,242,254,.3)' : 'rgba(64,158,255,.4)'
  const dims = report.value.dimensions || {}
  const tech = dims.technical_accuracy ?? 0, depth = dims.knowledge_depth ?? 0, logic = dims.logic ?? 0, match = dims.job_matching ?? 0

  myChart.setOption({
    tooltip: { trigger: 'item' },
    radar: {
      radius: '65%',
      indicator: [
        { name: `${isEnglish.value ? 'Technical' : '技术正确性'} (${tech})`, max: 100 },
        { name: `${isEnglish.value ? 'Depth' : '知识深度'} (${depth})`, max: 100 },
        { name: `${isEnglish.value ? 'Logic' : '逻辑严谨性'} (${logic})`, max: 100 },
        { name: `${isEnglish.value ? 'Matching' : '岗位匹配度'} (${match})`, max: 100 }
      ],
      axisName: { color: textColor, fontWeight: 'bold', fontSize: 13 },
      splitLine: { lineStyle: { color: isDarkMode.value ? 'rgba(255,255,255,.15)' : 'rgba(0,0,0,.1)' } },
      splitArea: { areaStyle: { color: isDarkMode.value ? ['rgba(255,255,255,.02)','rgba(255,255,255,.05)'] : ['rgba(0,0,0,.02)','rgba(0,0,0,.05)'] } },
      axisLine: { lineStyle: { color: isDarkMode.value ? 'rgba(255,255,255,.25)' : 'rgba(0,0,0,.2)' } }
    },
    series: [{
      type: 'radar',
      data: [{
        value: [tech, depth, logic, match],
        name: isEnglish.value ? 'Evaluation' : '能力评估',
        areaStyle: { color: areaColor },
        lineStyle: { color: lineColor, width: 3 },
        itemStyle: { color: lineColor },
        label: { show: true, formatter: '{c}', color: textColor, fontWeight: 'bold', fontSize: 12 }
      }]
    }]
  })
}

const goHome = () => {
  router.push({ path: '/', query: { theme: isDarkMode.value ? 'dark' : 'light', lang: isEnglish.value ? 'en' : 'zh' } })
}
</script>

<style scoped>
.report-wrapper{width:100vw;height:100vh;overflow-y:auto;overflow-x:hidden;position:relative;padding:60px 20px 80px;box-sizing:border-box;display:flex;justify-content:center;align-items:flex-start;transition:background .8s ease}
.theme-dark{background:radial-gradient(ellipse at bottom,#1b2735 0%,#090a0f 100%);color:#ffffff}
.theme-light{background:linear-gradient(135deg,#ffdee9 0%,#b5fffc 100%);color:#000000}

.stars-container{position:fixed;top:0;left:0;width:100vw;height:100vh;overflow:hidden;z-index:0;pointer-events:none}
.stars-container::before,.stars-container::after{content:'';position:absolute;top:0;left:0;width:100vw;height:200vh;background-image:radial-gradient(2px 2px at 20px 30px,#eee,rgba(0,0,0,0)),radial-gradient(2px 2px at 40px 70px,#fff,rgba(0,0,0,0)),radial-gradient(2px 2px at 50px 160px,#ddd,rgba(0,0,0,0)),radial-gradient(2px 2px at 90px 40px,#fff,rgba(0,0,0,0)),radial-gradient(2px 2px at 130px 80px,#fff,rgba(0,0,0,0)),radial-gradient(2px 2px at 160px 120px,#ddd,rgba(0,0,0,0));background-repeat:repeat;background-size:250px 250px;animation:stars-animation 120s linear infinite;opacity:.8}
.stars-container::after{background-size:400px 400px;animation:stars-animation 180s linear infinite;opacity:.5}
@keyframes stars-animation{0%{transform:translateY(0)}100%{transform:translateY(-50%)}}

.planets-container{position:fixed;top:0;left:0;width:100%;height:100%;z-index:0;pointer-events:none;overflow:hidden}
.planet{position:absolute;border-radius:50%}
.planet-purple{width:200px;height:200px;bottom:-50px;left:-50px;background:radial-gradient(circle at 30% 30%,#6a11cb 0%,#2575fc 100%);box-shadow:inset -20px -20px 40px rgba(0,0,0,.6),0 0 50px rgba(37,117,252,.3);animation:float 12s ease-in-out infinite}
.planet-purple .ring{position:absolute;top:50%;left:50%;width:340px;height:80px;transform:translate(-50%,-50%) rotate(-20deg);border-radius:50%;border:15px solid rgba(180,200,255,.2);border-top:15px solid rgba(180,200,255,.6)}
.planet-pink{width:100px;height:100px;top:40%;right:8%;background:radial-gradient(circle at 30% 30%,#ff9a9e 0%,#fecfef 100%);box-shadow:inset -10px -10px 20px rgba(0,0,0,.4),0 0 40px rgba(255,154,158,.5);animation:float 8s ease-in-out infinite alternate}
.planet-dark{width:60px;height:60px;top:15%;left:15%;background:radial-gradient(circle at 30% 30%,#4b6cb7 0%,#182848 100%);box-shadow:inset -5px -5px 15px rgba(0,0,0,.8),0 0 20px rgba(75,108,183,.3);animation:float 15s ease-in-out infinite}
@keyframes float{0%{transform:translateY(0)}50%{transform:translateY(-20px)}100%{transform:translateY(0)}}

.hanging-stars{position:fixed;top:0;left:0;width:100%;height:100%;z-index:1;pointer-events:none}
.hanging-item{position:absolute;top:0;display:flex;flex-direction:column;align-items:center;transform-origin:top center;animation:swing 4s ease-in-out infinite alternate}
.item-1{left:10vw;animation-delay:0s}.item-2{left:85vw;animation-delay:1s}.item-3{left:25vw;animation-delay:2s}.item-4{left:75vw;animation-delay:.5s}
.thread{width:2px;background:linear-gradient(to bottom,rgba(255,255,255,.8),rgba(255,235,150,.2));box-shadow:0 0 5px rgba(255,235,150,.5)}
.item-1 .thread{height:15vh}.item-2 .thread{height:25vh}.item-3 .thread{height:10vh}.item-4 .thread{height:30vh}
.star-glow{color:#fff5b8;font-size:24px;margin-top:-5px;text-shadow:0 0 10px #ffd166,0 0 20px #ffd166;animation:twinkle 2s ease-in-out infinite alternate}
.item-2 .star-glow,.item-4 .star-glow{font-size:18px}.item-3 .star-glow{font-size:30px}
@keyframes swing{0%{transform:rotate(-8deg)}100%{transform:rotate(8deg)}}
@keyframes twinkle{0%{opacity:.6;transform:scale(.9)}100%{opacity:1;transform:scale(1.1)}}

.path-container{position:fixed;top:0;left:0;width:100%;height:100%;z-index:0;pointer-events:none;overflow:hidden}
.road{position:absolute;bottom:-20vh;right:-20vw;width:150vw;height:120px;background:#ffd166;transform:rotate(-35deg);transform-origin:bottom right;box-shadow:0 10px 30px rgba(255,209,102,.4)}
.road-line{position:absolute;top:50%;left:0;width:100%;height:6px;background:repeating-linear-gradient(to right,#fff 0,#fff 30px,transparent 30px,transparent 60px);transform:translateY(-50%);opacity:.9}
.offer-letter{position:absolute;top:15%;left:10%;background:#fff;padding:20px 30px;border-radius:16px;display:flex;align-items:center;gap:15px;box-shadow:0 15px 35px rgba(0,0,0,.1),0 0 0 4px #ffd166;animation:float-letter 3s ease-in-out infinite alternate}
.envelope-icon{font-size:40px}.letter-content{display:flex;flex-direction:column}.letter-content .title{font-size:20px;font-weight:900;color:#FF6B6B}.letter-content .sub{font-size:12px;color:#888;letter-spacing:1px}
@keyframes float-letter{0%{transform:translateY(0) rotate(-2deg)}100%{transform:translateY(-20px) rotate(2deg)}}

.top-controls{position:fixed;top:25px;right:30px;display:flex;gap:10px;z-index:10;flex-wrap:wrap;justify-content:flex-end;max-width:70vw}
.ctrl-btn{padding:10px 16px;border-radius:30px;cursor:pointer;font-weight:bold;font-size:13px;transition:all .3s ease;box-shadow:0 4px 15px rgba(0,0,0,.1);display:flex;align-items:center;gap:6px}
.theme-dark .ctrl-btn{background:rgba(255,255,255,.1);color:#fff;border:1px solid rgba(255,255,255,.2)}
.theme-dark .ctrl-btn:hover{background:rgba(255,255,255,.2);box-shadow:0 0 15px rgba(255,255,255,.3)}
.theme-light .ctrl-btn{background:#fff;color:#000;border:1px solid rgba(0,0,0,.12)}
.theme-light .ctrl-btn:hover{background:#FFD166;color:#000;box-shadow:0 4px 15px rgba(255,209,102,.4)}

/* 悬浮回到顶部/底部 */
.float-btns{position:fixed;right:22px;top:50%;transform:translateY(-50%);display:flex;flex-direction:column;gap:10px;z-index:20}
.float-btn{width:38px;height:38px;border-radius:50%;cursor:pointer;font-size:16px;display:flex;align-items:center;justify-content:center;border:1px solid rgba(255,255,255,.2);transition:all .25s ease}
.theme-dark .float-btn{background:rgba(0,0,0,.55);color:#fff;border-color:rgba(0,242,254,.35)}
.theme-dark .float-btn:hover{background:rgba(0,242,254,.2);border-color:#00f2fe}
.theme-light .float-btn{background:#fff;color:#000;border-color:rgba(0,0,0,.15);box-shadow:0 4px 12px rgba(0,0,0,.12)}
.theme-light .float-btn:hover{background:#FFD166}

.report-container{position:relative;z-index:3;width:min(960px,92vw);background:rgba(255,255,255,.05);backdrop-filter:blur(15px);border-radius:24px;padding:32px 36px;box-sizing:border-box;border:1px solid rgba(0,242,254,.2);box-shadow:0 15px 50px rgba(0,0,0,.5),0 0 20px rgba(0,242,254,.1);color:#ffffff}
.theme-light .report-container{background:rgba(255,255,255,.92);border:1px solid rgba(255,209,102,.55);box-shadow:0 15px 50px rgba(0,0,0,.08),0 0 0 4px rgba(255,209,102,.25);color:#000000}

.report-title{font-size:30px;font-weight:900;text-align:center;margin:0 0 18px;color:#00f2fe;text-shadow:0 0 12px rgba(0,242,254,.35)}
.theme-light .report-title{color:#FF6B6B;text-shadow:none}

.report-config-bar{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin-bottom:22px}
.config-pill{font-size:12px;padding:4px 12px;border-radius:14px;background:rgba(0,242,254,.12);color:#ffffff;border:1px solid rgba(0,242,254,.3);white-space:nowrap}
.theme-light .config-pill{background:#FFF5B8;color:#000000;border-color:#FFD166}

.top-radar-section{
  display:grid;
  grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);
  grid-template-rows:auto auto;
  gap:16px 24px;
  align-items:center;
  margin-bottom:24px;
}
.chart-box{grid-row:span 2;width:100%;height:340px;min-height:280px}
.dimensions-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.dim-card{padding:14px;border-radius:14px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);display:flex;flex-direction:column;align-items:center;gap:4px;color:#ffffff}
.theme-light .dim-card{background:#f8fafc;border-color:#e2ebe8;color:#000000}
.dim-val{font-size:26px;font-weight:900;color:#00f2fe}
.theme-light .dim-val{color:#409EFF}
.dim-name{font-size:12px;color:#ffffff;opacity:.92}
.theme-light .dim-name{color:#000000;opacity:.85}

.total-score-bar{margin-top:0;padding:14px 20px;border-radius:14px;background:rgba(255,8,68,.12);border:1px solid rgba(255,8,68,.3);display:flex;align-items:baseline;gap:10px;justify-content:center;color:#ffffff}
.theme-light .total-score-bar{background:#ffe4e6;border-color:#ff4d4f;color:#000000}
.total-label{font-size:14px;color:#ffffff;opacity:.9}
.theme-light .total-label{color:#000000;opacity:.85}
.total-num{font-size:44px;font-weight:900;color:#ff4d6d}
.theme-light .total-num{color:#FF6B6B}
.total-unit{font-size:14px;color:#ffffff;opacity:.9}
.theme-light .total-unit{color:#000000;opacity:.85}

.details{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.section{padding:16px 20px;border-radius:16px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);color:#ffffff}
.theme-light .section{background:#fafafa;border-color:#e6e6e6;color:#000000}
.section.highlight{border-left:4px solid #34d399}
.section.weakness{border-left:4px solid #ff4d6d}
.section.suggestion{border-left:4px solid #FFD166}
.details .section.suggestion,.details .section.chat-history{grid-column:1 / -1}
.section h3{margin:0 0 10px;font-size:16px;color:#ffffff}
.theme-light .section h3{color:#000000}
.section ul{margin:0;padding-left:20px;line-height:1.7;font-size:14px;color:#ffffff}
.theme-light .section ul{color:#000000}
.section li{margin-bottom:4px;color:#ffffff}
.theme-light .section li{color:#000000}

/* ===== 对话记录：短气泡 + 星空白字 / 多巴胺黑字 ===== */
.chat-history{border-left:4px solid #4ECDC4}
.chat-list{display:flex;flex-direction:column;gap:12px}
.chat-row{display:flex;gap:10px;align-items:flex-start}
.chat-row.ai{justify-content:flex-start}
.chat-row.user{flex-direction:row-reverse;justify-content:flex-start}
.chat-avatar{width:34px;height:34px;border-radius:50%;flex-shrink:0;display:flex;align-items:center;justify-content:center;font-size:16px;overflow:hidden;background:rgba(255,255,255,.15)}
.theme-light .chat-avatar{background:#f4f7f6}
.avatar-img{width:100%;height:100%;object-fit:cover;border-radius:50%;display:block}

.chat-content{flex:0 1 auto;min-width:0;max-width:72%;display:flex;flex-direction:column}
.chat-row.ai .chat-content{align-items:flex-start}
.chat-row.user .chat-content{align-items:flex-end;text-align:right}

.chat-role{font-size:12px;margin-bottom:4px;color:#ffffff;opacity:.85}
.theme-light .chat-role{color:#000000;opacity:.85}

.chat-text{display:inline-block;width:fit-content;max-width:100%;padding:10px 14px;border-radius:14px;font-size:14px;line-height:1.55;white-space:pre-wrap;word-break:break-word;text-align:left}

.theme-dark .chat-text{color:#ffffff;background:rgba(0,242,254,.12);border:1px solid rgba(0,242,254,.3)}
.theme-dark .chat-row.user .chat-text{color:#ffffff;background:rgba(255,8,68,.16);border-color:rgba(255,8,68,.35)}

.theme-light .chat-text{color:#000000;background:#FFF5B8;border:1px solid #FFD166}
.theme-light .chat-row.user .chat-text{color:#000000;background:#A8E6CF;border-color:#4ECDC4}

.actions{display:flex;justify-content:center;margin-top:24px}
.retry-btn{padding:12px 32px;border:none;border-radius:26px;font-size:15px;font-weight:bold;cursor:pointer;color:#fff;background:linear-gradient(45deg,#00f2fe,#4facfe);transition:all .3s}
.theme-light .retry-btn{background:#FF6B6B;color:#fff}
.retry-btn:hover{transform:translateY(-2px);box-shadow:0 8px 20px rgba(0,242,254,.35)}
.theme-light .retry-btn:hover{box-shadow:0 8px 20px rgba(255,107,107,.35)}
.empty-state{position:relative;z-index:3;text-align:center;color:#ffffff;padding:40px 20px}
.theme-light .empty-state{color:#000000}

@media (max-width:820px){
  .top-radar-section{grid-template-columns:1fr}
  .chart-box{grid-row:auto;height:280px}
  .dimensions-grid{grid-template-columns:1fr 1fr}
  .details{grid-template-columns:1fr}
  .chat-content{max-width:82%}
  .float-btns{right:12px}
}
</style>