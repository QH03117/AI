<template>
  <div :class="['report-wrapper', isDarkMode ? 'theme-dark' : 'theme-light']">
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

    <div class="report-container" v-if="report">
      <h1 class="report-title">{{ t.title }}</h1>


      <div class="report-config-bar" v-if="sessionMeta">
        <span class="config-pill" v-if="sessionMeta.jobLabel || sessionMeta.job">
          {{ sessionMeta.jobLabel || (sessionMeta.job === 'java_backend' ? (isEnglish ? 'Java Backend' : 'Java 后端工程师') : (isEnglish ? 'Web Frontend' : 'Web 前端工程师')) }}
        </span>
        <span class="config-pill" v-if="sessionMeta.mode">
          {{ sessionMeta.mode === 'full_mock' ? (isEnglish ? '🎯 Full Mock' : '🎯 完全模拟面试') : (isEnglish ? '♾️ Infinite' : '♾️ 无限模式') }}
        </span>
        <span class="config-pill" v-if="sessionMeta.style">
          {{ sessionMeta.style === 'strict' ? (isEnglish ? '😤 Strict' : '😤 严厉模式') : (isEnglish ? '🙂 Normal' : '🙂 正常模式') }}
        </span>
        <span class="config-pill" v-if="difficultyLabel">🎯 {{ difficultyLabel }}</span>
        <span class="config-pill" v-if="sessionMeta.resumeName">📄 {{ sessionMeta.resumeName }}</span>
        <span class="config-pill" v-if="sessionMeta.createdAt">🕒 {{ formatMetaTime(sessionMeta.createdAt) }}</span>
      </div>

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

      <div class="actions">
        <button class="retry-btn" @click="regenerateReport" :disabled="regenerating">
          {{ regenerating
            ? (isEnglish ? 'Generating...' : '生成中...')
            : (isEnglish ? '🔄 Regenerate Report' : '🔄 重新生成报告') }}
        </button>
        <button class="retry-btn" @click="goHome">{{ t.retryBtn }}</button>
      </div>
    </div>

    <div class="empty-state" v-else>
      <p>{{ t.noData }}</p>
      <div class="actions">
        <button v-if="sessionMeta?.sessionId" class="retry-btn" @click="regenerateReport" :disabled="regenerating">
          {{ regenerating
            ? (isEnglish ? 'Generating...' : '生成中...')
            : (isEnglish ? '🔄 Regenerate Report' : '🔄 重新生成报告') }}
        </button>
        <button class="retry-btn" @click="goHome">{{ t.retryBtn }}</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import * as echarts from 'echarts'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const API_BASE = ''

const report = ref(null)
let myChart = null
const chatMessages = ref([])
const sessionMeta = ref(null)
const regenerating = ref(false)

const loadAvatar = (key, fallback) => {
  try { return JSON.parse(localStorage.getItem(key) || 'null') || fallback } catch { return fallback }
}
const userAvatar = ref(loadAvatar('user_avatar', { type: 'emoji', value: '🙋‍♂️', bg: '' }))
const aiAvatar = ref(loadAvatar('ai_avatar', { type: 'emoji', value: '', bg: '' }))
const avatarStyle = (av) => (av && av.bg ? { background: av.bg } : {})
const getAiAvatarValue = (av) => (av && av.value ? av.value : (sessionMeta.value?.style === 'strict' ? '😤' : '🤖'))

const formatMetaTime = (ts) => {
  if (!ts) return ''
  if (typeof ts === 'string') return ts
  const d = new Date(ts)
  const p = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`
}


const chatMessages = ref([])


const sessionMeta = ref(null)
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
  zh: {
    title: '面试评估报告',
    totalScore: '总分',
    highlights: '个人亮点',
    weaknesses: '待改进项',
    suggestions: '改进建议',
    retryBtn: '再测一次',
    noData: '未找到报告数据，请重新面试。'
  },
  en: {
    title: 'Interview Report',
    totalScore: 'Total Score',
    highlights: 'Highlights',
    weaknesses: 'Weaknesses',
    suggestions: 'Suggestions',
    retryBtn: 'Test Again',
    noData: 'No report data found. Please try again.'
  }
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



onMounted(() => {
  const dataStr = localStorage.getItem('interview_report')
  const sessionStr = localStorage.getItem('interview_report_session')
  if (sessionStr) {
    try {
      const session = JSON.parse(sessionStr)
      chatMessages.value = session.messages || []
      sessionMeta.value = session
      if (session.userAvatar) userAvatar.value = session.userAvatar
      if (session.aiAvatar) aiAvatar.value = session.aiAvatar
    } catch { chatMessages.value = [] }
  }
  if (dataStr) {
    try {
      report.value = JSON.parse(dataStr)
      nextTick(() => setTimeout(() => initChart(), 100))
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

  const textColor = isDarkMode.value ? '#a0aab5' : '#555'
  const lineColor = isDarkMode.value ? '#00f2fe' : '#409EFF'
  const areaColor = isDarkMode.value ? 'rgba(0,242,254,.3)' : 'rgba(64,158,255,.4)'
  const dims = report.value.dimensions || {}
  const tech = dims.technical_accuracy ?? 0
  const depth = dims.knowledge_depth ?? 0
  const logic = dims.logic ?? 0
  const match = dims.job_matching ?? 0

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
      splitLine: { lineStyle: { color: isDarkMode.value ? 'rgba(255,255,255,.12)' : 'rgba(0,0,0,.1)' } },
      splitArea: { areaStyle: { color: isDarkMode.value ? ['rgba(255,255,255,.02)','rgba(255,255,255,.05)'] : ['rgba(0,0,0,.02)','rgba(0,0,0,.05)'] } },
      axisLine: { lineStyle: { color: isDarkMode.value ? 'rgba(255,255,255,.2)' : 'rgba(0,0,0,.2)' } }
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

const regenerateReport = async () => {
  const sid = sessionMeta.value?.sessionId
  if (!sid) {
    alert(isEnglish.value ? 'No session info, cannot regenerate.' : '缺少会话信息，无法重新生成。')
    return
  }

  regenerating.value = true
  try {
    const user = JSON.parse(localStorage.getItem('current_user') || 'null')
    const userId = user?.id || 1

    let lastError = null
    for (let attempt = 0; attempt < 3; attempt++) {
      try {
        const res = await axios.post(
          `${API_BASE}/api/interview/report?session_id=${sid}&job_type=${sessionMeta.value?.job || 'java_backend'}&user_id=${userId}`
        )
        if (res.data?.error || !res.data?.report) {
          throw new Error(res.data?.error || '生成失败')
        }

        const newReport = res.data.report
        report.value = newReport
        localStorage.setItem('interview_report', JSON.stringify(newReport))

        sessionMeta.value = { ...sessionMeta.value, report: newReport }
        localStorage.setItem('interview_report_session', JSON.stringify(sessionMeta.value))

        nextTick(() => setTimeout(() => initChart(), 100))
        return
      } catch (e) {
        lastError = e
        if (attempt < 2) await new Promise(resolve => setTimeout(resolve, 2000))
      }
    }
    throw lastError || new Error('生成失败')
  } catch (e) {
    alert(isEnglish.value ? 'Regenerate failed, please try again.' : '重新生成报告失败，请稍后重试。')
  } finally {
    regenerating.value = false
  }
}

const goHome = () => {
  router.push({
    path: '/',
    query: {
      theme: isDarkMode.value ? 'dark' : 'light',
      lang: isEnglish.value ? 'en' : 'zh'
    }
  })
}
</script>

<style scoped>
.report-wrapper{width:100vw;height:100vh;overflow-y:auto;overflow-x:hidden;position:relative;padding:60px 20px 80px;box-sizing:border-box;display:flex;justify-content:center;align-items:flex-start;transition:background .8s ease}
.theme-dark{background:radial-gradient(ellipse at bottom,#1b2735 0%,#090a0f 100%)}.theme-light{background:linear-gradient(135deg,#ffdee9 0%,#b5fffc 100%)}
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
.envelope-icon{font-size:40px}.letter-content{display:flex;flex-direction:column}.letter-content .title{font-size:20px;font-weight:900;color:#ff6b6b}.letter-content .sub{font-size:12px;color:#888;letter-spacing:1px}
@keyframes float-letter{0%{transform:translateY(0) rotate(-2deg)}100%{transform:translateY(-20px) rotate(2deg)}}
.top-controls{position:fixed;top:25px;right:30px;display:flex;gap:12px;z-index:10}
.ctrl-btn{padding:10px 18px;border-radius:30px;cursor:pointer;font-weight:bold;font-size:14px;transition:all .3s ease;box-shadow:0 4px 15px rgba(0,0,0,.1)}
.theme-dark .ctrl-btn{background:rgba(255,255,255,.1);color:#fff;border:1px solid rgba(255,255,255,.2)}
.theme-dark .ctrl-btn:hover{background:rgba(255,255,255,.2);box-shadow:0 0 15px rgba(255,255,255,.3)}
.theme-light .ctrl-btn{background:#fff;color:#ff6b6b;border:none}
.theme-light .ctrl-btn:hover{background:#ff6b6b;color:#fff;box-shadow:0 4px 15px rgba(255,107,107,.4)}
.report-container{position:relative;z-index:2;width:90vw;max-width:900px;border-radius:24px;padding:36px 40px;display:flex;flex-direction:column;gap:24px;transition:all .5s ease}
.theme-dark .report-container{background:rgba(255,255,255,.05);backdrop-filter:blur(15px);border:1px solid rgba(0,242,254,.2);box-shadow:0 15px 50px rgba(0,0,0,.6)}
.theme-light .report-container{background:rgba(255,255,255,.9);box-shadow:0 15px 50px rgba(0,0,0,.1),0 0 0 4px rgba(255,209,102,.3)}
.report-title{text-align:center;font-size:32px;margin:0;font-weight:900}
.theme-dark .report-title{color:#00f2fe;text-shadow:0 0 15px rgba(0,242,254,.4)}.theme-light .report-title{color:#ff6b6b}
.top-radar-section{display:flex;flex-direction:column;align-items:center;gap:20px;padding:25px 20px;border-radius:18px}
.theme-dark .top-radar-section{background:rgba(0,0,0,.2)}.theme-light .top-radar-section{background:#f8fafc}
.chart-box{width:100%;max-width:480px;height:320px}
.dimensions-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;width:100%;max-width:680px}
.dim-card{display:flex;flex-direction:column;align-items:center;justify-content:center;padding:12px 8px;border-radius:14px;transition:transform .2s}
.dim-card:hover{transform:translateY(-3px)}
.theme-dark .dim-card{background:rgba(255,255,255,.05);border:1px solid rgba(0,242,254,.15)}
.theme-light .dim-card{background:#fff;box-shadow:0 4px 12px rgba(0,0,0,.05);border:1px solid #f0f0f0}
.dim-val{font-size:26px;font-weight:900;line-height:1.1}.theme-dark .dim-val{color:#00f2fe}.theme-light .dim-val{color:#409eff}
.dim-name{font-size:12px;margin-top:5px;font-weight:bold}.theme-dark .dim-name{color:#a0aab5}.theme-light .dim-name{color:#666}
.total-score-bar{display:flex;align-items:baseline;justify-content:center;gap:10px;padding:10px 30px;border-radius:30px}
.theme-dark .total-score-bar{background:rgba(0,242,254,.1);border:1px solid rgba(0,242,254,.3)}
.theme-light .total-score-bar{background:#fff5b8;border:2px solid #ffd166}
.total-label{font-size:16px;font-weight:bold}.theme-dark .total-label{color:#a0aab5}.theme-light .total-label{color:#d68a00}
.total-num{font-size:46px;font-weight:900;line-height:1;background-clip:text;-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.theme-dark .total-num{background-image:linear-gradient(135deg,#00f2fe,#4facfe)}.theme-light .total-num{background-image:linear-gradient(135deg,#ff6b6b,#e6a23c)}
.total-unit{font-size:16px;font-weight:bold}.theme-dark .total-unit{color:#00f2fe}.theme-light .total-unit{color:#d68a00}
.details{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.section{padding:24px;border-radius:16px;transition:all .3s}
.theme-dark .section{background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.05)}
.theme-light .section{background:#fff;box-shadow:0 4px 15px rgba(0,0,0,.04)}
.section h3{margin:0 0 15px 0;font-size:18px;display:flex;align-items:center;gap:8px}.theme-dark .section h3{color:#fff}.theme-light .section h3{color:#333}
.section ul{padding-left:20px;margin:0;display:flex;flex-direction:column;gap:10px}
.section li{line-height:1.6;font-size:15px}.theme-dark .section li{color:#a0aab5}.theme-light .section li{color:#555}
.highlight{border-top:4px solid #67c23a}.weakness{border-top:4px solid #f56c6c}.suggestion{border-top:4px solid #e6a23c;grid-column:span 2}
.actions{display:flex;justify-content:center;align-items:center;gap:14px;flex-wrap:wrap;margin-top:10px}
.retry-btn{padding:14px 42px;border:none;border-radius:30px;font-size:16px;font-weight:bold;cursor:pointer;transition:all .3s}
.theme-dark .retry-btn{background:linear-gradient(45deg,#00f2fe,#4facfe);color:#000;box-shadow:0 0 15px rgba(0,242,254,.4)}
.theme-light .retry-btn{background:#ff6b6b;color:#fff;box-shadow:0 6px 20px rgba(255,107,107,.4)}
.retry-btn:disabled{opacity:.6;cursor:not-allowed}
.empty-state{position:relative;z-index:2;text-align:center;color:#888;margin-top:20vh}.empty-state p{font-size:18px;margin-bottom:20px}
.chat-history{grid-column:span 2;border-top:4px solid #409eff}.theme-dark .chat-history{border-top-color:#00f2fe}
.chat-list{display:flex;flex-direction:column;gap:14px;max-height:420px;overflow-y:auto;padding-right:4px}
.chat-row{display:flex;gap:10px;align-items:flex-start}.chat-row.user{flex-direction:row-reverse}
.chat-avatar{width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;flex-shrink:0;font-size:16px;background:rgba(255,255,255,.1);overflow:hidden}
.avatar-img{width:100%;height:100%;object-fit:cover;border-radius:50%;display:block}
.theme-light .chat-avatar{background:#f0f0f0}
.chat-content{max-width:78%;display:flex;flex-direction:column;gap:3px}.chat-row.user .chat-content{align-items:flex-end}
.chat-role{font-size:12px;opacity:.65}
.chat-text{padding:10px 14px;border-radius:14px;font-size:14px;line-height:1.55;white-space:pre-wrap;word-break:break-word}
.theme-dark .chat-row.ai .chat-text{background:rgba(0,242,254,.1);border:1px solid rgba(0,242,254,.25);color:#e0e0e0}
.theme-dark .chat-row.user .chat-text{background:rgba(255,8,68,.15);border:1px solid rgba(255,8,68,.35);color:#fff}
.theme-light .chat-row.ai .chat-text{background:#fff5b8;border:1px solid #ffd166;color:#333}
.theme-light .chat-row.user .chat-text{background:#a8e6cf;border:1px solid #4ecdc4;color:#2d3436}
.report-config-bar{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:-8px}
.config-pill{font-size:12px;font-weight:bold;padding:5px 12px;border-radius:20px;background:rgba(0,242,254,.12);border:1px solid rgba(0,242,254,.3);color:#00f2fe}
.theme-light .config-pill{background:#fff5b8;border:1px solid #ffd166;color:#d68a00}
@media (max-width:768px){.dimensions-grid{grid-template-columns:repeat(2,1fr)}.details{grid-template-columns:1fr}.suggestion,.chat-history{grid-column:span 1}.report-container{padding:24px 20px}}
</style>