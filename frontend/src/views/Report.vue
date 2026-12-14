<template>
  <!-- 动态绑定主题类名 -->
  <div :class="['report-wrapper', isDarkMode ? 'theme-dark' : 'theme-light']">
    
    <!-- 1. 星空背景 (暗黑模式) -->
    <div class="stars-container" v-show="isDarkMode"></div>

    <!-- 2. 星球特效 (暗黑模式) -->
    <div class="planets-container" v-show="isDarkMode">
      <div class="planet planet-purple"><div class="ring"></div></div>
      <div class="planet planet-pink"></div>
      <div class="planet planet-dark"></div>
    </div>

    <!-- 3. 多巴胺模式背景：斜向 Offer 之路 (明亮模式) -->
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

    <!-- 4. 流苏挂星星 (暗黑模式) -->
    <div class="hanging-stars" v-show="isDarkMode">
      <div class="hanging-item item-1"><div class="thread"></div><div class="star-glow">★</div></div>
      <div class="hanging-item item-2"><div class="thread"></div><div class="star-glow">★</div></div>
      <div class="hanging-item item-3"><div class="thread"></div><div class="star-glow">★</div></div>
      <div class="hanging-item item-4"><div class="thread"></div><div class="star-glow">★</div></div>
    </div>

    <!-- 5. 右上角控制栏 -->
    <div class="top-controls">
      <button class="ctrl-btn" @click="toggleLang">
        {{ isEnglish ? '中' : 'EN' }}
      </button>
      <button class="ctrl-btn" @click="toggleTheme">
        {{ isDarkMode ? (isEnglish ? '☀️ Light' : '☀️ 切换多巴胺风') : (isEnglish ? '🌙 Dark' : '🌙 切换星空风') }}
      </button>
    </div>

    <!-- 6. 报告主体内容 -->
    <div class="report-container" v-if="report">
      <h1 class="report-title">{{ t.title }}</h1>
      
      <!-- 顶部：雷达图 + 具体各维度分数 + 总分 -->
      <div class="top-radar-section">
        <!-- 雷达图放上面居中 -->
        <div id="radar-chart" class="chart-box"></div>

        <!-- 各维度具体分数卡片 -->
        <div class="dimensions-grid">
          <div class="dim-card">
            <span class="dim-val">{{ report.dimensions.technical_accuracy ?? 0 }}</span>
            <span class="dim-name">{{ isEnglish ? 'Technical Accuracy' : '技术正确性' }}</span>
          </div>
          <div class="dim-card">
            <span class="dim-val">{{ report.dimensions.knowledge_depth ?? 0 }}</span>
            <span class="dim-name">{{ isEnglish ? 'Knowledge Depth' : '知识深度' }}</span>
          </div>
          <div class="dim-card">
            <span class="dim-val">{{ report.dimensions.logic ?? 0 }}</span>
            <span class="dim-name">{{ isEnglish ? 'Logical Rigor' : '逻辑严谨性' }}</span>
          </div>
          <div class="dim-card">
            <span class="dim-val">{{ report.dimensions.job_matching ?? 0 }}</span>
            <span class="dim-name">{{ isEnglish ? 'Job Matching' : '岗位匹配度' }}</span>
          </div>
        </div>

        <!-- 总分展示 -->
        <div class="total-score-bar">
          <span class="total-label">{{ t.totalScore }}</span>
          <span class="total-num">{{ report.total_score }}</span>
          <span class="total-unit">{{ isEnglish ? 'pts' : '分' }}</span>
        </div>
      </div>

      <!-- 详情分析 -->
      <div class="details">
        <div class="section highlight">
          <h3>✨ {{ t.highlights }}</h3>
          <ul>
            <li v-for="item in report.highlights" :key="item">{{ item }}</li>
          </ul>
        </div>
        
        <div class="section weakness">
          <h3>⚠️ {{ t.weaknesses }}</h3>
          <ul>
            <li v-for="item in report.weaknesses" :key="item">{{ item }}</li>
          </ul>
        </div>
        
        <div class="section suggestion">
          <h3>💡 {{ t.suggestions }}</h3>
          <ul>
            <li v-for="item in report.suggestions" :key="item">{{ item }}</li>
          </ul>
        </div>
      </div>
      
      <!-- 底部操作按钮 -->
      <div class="actions">
        <button class="retry-btn" @click="goHome">{{ t.retryBtn }}</button>
      </div>
    </div>

    <!-- 数据为空时的提示 -->
    <div class="empty-state" v-else>
      <p>{{ t.noData }}</p>
      <button class="retry-btn" @click="goHome">{{ t.retryBtn }}</button>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import * as echarts from 'echarts'

const route = useRoute()
const router = useRouter()

const report = ref(null)
let myChart = null

// 主题与语言状态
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
const t = computed(() => isEnglish.value ? dict.en : dict.zh)

const toggleTheme = () => {
  isDarkMode.value = !isDarkMode.value
  setTimeout(() => {
    initChart()
  }, 100)
}

const toggleLang = () => {
  isEnglish.value = !isEnglish.value
  setTimeout(() => {
    initChart()
  }, 100)
}

onMounted(() => {
  const dataStr = localStorage.getItem('interview_report')
  if (dataStr) {
    try {
      report.value = JSON.parse(dataStr)
      nextTick(() => {
        setTimeout(() => {
          initChart()
        }, 100)
      })
    } catch (e) {
      console.error("报告解析失败", e)
    }
  }
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  if (myChart) myChart.dispose()
})

const handleResize = () => {
  if (myChart) myChart.resize()
}

const initChart = () => {
  const chartDom = document.getElementById('radar-chart')
  if (!chartDom || !report.value) return
  
  if (myChart) {
    myChart.dispose()
  }
  myChart = echarts.init(chartDom)
  
  const textColor = isDarkMode.value ? '#a0aab5' : '#555'
  const lineColor = isDarkMode.value ? '#00f2fe' : '#409EFF'
  const areaColor = isDarkMode.value ? 'rgba(0, 242, 254, 0.3)' : 'rgba(64, 158, 255, 0.4)'
  const dims = report.value.dimensions || {}

  const tech = dims.technical_accuracy ?? 0
  const depth = dims.knowledge_depth ?? 0
  const logic = dims.logic ?? 0
  const match = dims.job_matching ?? 0

  const option = {
    tooltip: {
      trigger: 'item'
    },
    radar: {
      radius: '65%',
      indicator: [
        { name: `${isEnglish.value ? 'Technical' : '技术正确性'} (${tech})`, max: 100 },
        { name: `${isEnglish.value ? 'Depth' : '知识深度'} (${depth})`, max: 100 },
        { name: `${isEnglish.value ? 'Logic' : '逻辑严谨性'} (${logic})`, max: 100 },
        { name: `${isEnglish.value ? 'Matching' : '岗位匹配度'} (${match})`, max: 100 }
      ],
      axisName: {
        color: textColor,
        fontWeight: 'bold',
        fontSize: 13
      },
      splitLine: {
        lineStyle: {
          color: isDarkMode.value ? 'rgba(255,255,255,0.12)' : 'rgba(0,0,0,0.1)'
        }
      },
      splitArea: {
        areaStyle: {
          color: isDarkMode.value 
            ? ['rgba(255,255,255,0.02)', 'rgba(255,255,255,0.05)'] 
            : ['rgba(0,0,0,0.02)', 'rgba(0,0,0,0.05)']
        }
      },
      axisLine: {
        lineStyle: {
          color: isDarkMode.value ? 'rgba(255,255,255,0.2)' : 'rgba(0,0,0,0.2)'
        }
      }
    },
    series: [{
      type: 'radar',
      data: [
        {
          value: [tech, depth, logic, match],
          name: isEnglish.value ? 'Evaluation' : '能力评估',
          areaStyle: { color: areaColor },
          lineStyle: { color: lineColor, width: 3 },
          itemStyle: { color: lineColor },
          // 在雷达图每个顶点上直接显示具体分数
          label: {
            show: true,
            formatter: '{c}',
            color: textColor,
            fontWeight: 'bold',
            fontSize: 12
          }
        }
      ]
    }]
  }
  myChart.setOption(option)
}

// 返回首页，保持主题和语言一致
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
/* ================= 1. 外层容器：允许垂直滚动 ================= */
.report-wrapper {
  width: 100vw;
  height: 100vh;
  overflow-y: auto;
  overflow-x: hidden;
  position: relative;
  padding: 60px 20px 80px;
  box-sizing: border-box;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  transition: background 0.8s ease;
}
.theme-dark { background: radial-gradient(ellipse at bottom, #1B2735 0%, #090A0F 100%); }
.theme-light { background: linear-gradient(135deg, #FFDEE9 0%, #B5FFFC 100%); }

/* ================= 2. 背景特效层 (与Home完全同步) ================= */
.stars-container { position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; overflow: hidden; z-index: 0; pointer-events: none; }
.stars-container::before, .stars-container::after { content: ""; position: absolute; top: 0; left: 0; width: 100vw; height: 200vh; background-image: radial-gradient(2px 2px at 20px 30px, #eee, rgba(0,0,0,0)), radial-gradient(2px 2px at 40px 70px, #fff, rgba(0,0,0,0)), radial-gradient(2px 2px at 50px 160px, #ddd, rgba(0,0,0,0)), radial-gradient(2px 2px at 90px 40px, #fff, rgba(0,0,0,0)), radial-gradient(2px 2px at 130px 80px, #fff, rgba(0,0,0,0)), radial-gradient(2px 2px at 160px 120px, #ddd, rgba(0,0,0,0)); background-repeat: repeat; background-size: 250px 250px; animation: stars-animation 120s linear infinite; opacity: 0.8; }
.stars-container::after { background-size: 400px 400px; animation: stars-animation 180s linear infinite; opacity: 0.5; }
@keyframes stars-animation { 0% { transform: translateY(0); } 100% { transform: translateY(-50%); } }

.planets-container { position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: 0; pointer-events: none; overflow: hidden; }
.planet { position: absolute; border-radius: 50%; }
.planet-purple { width: 200px; height: 200px; bottom: -50px; left: -50px; background: radial-gradient(circle at 30% 30%, #6a11cb 0%, #2575fc 100%); box-shadow: inset -20px -20px 40px rgba(0,0,0,0.6), 0 0 50px rgba(37, 117, 252, 0.3); animation: float 12s ease-in-out infinite; }
.planet-purple .ring { position: absolute; top: 50%; left: 50%; width: 340px; height: 80px; transform: translate(-50%, -50%) rotate(-20deg); border-radius: 50%; border: 15px solid rgba(180, 200, 255, 0.2); border-top: 15px solid rgba(180, 200, 255, 0.6); }
.planet-pink { width: 100px; height: 100px; top: 40%; right: 8%; background: radial-gradient(circle at 30% 30%, #ff9a9e 0%, #fecfef 100%); box-shadow: inset -10px -10px 20px rgba(0,0,0,0.4), 0 0 40px rgba(255, 154, 158, 0.5); animation: float 8s ease-in-out infinite alternate; }
.planet-dark { width: 60px; height: 60px; top: 15%; left: 15%; background: radial-gradient(circle at 30% 30%, #4b6cb7 0%, #182848 100%); box-shadow: inset -5px -5px 15px rgba(0,0,0,0.8), 0 0 20px rgba(75, 108, 183, 0.3); animation: float 15s ease-in-out infinite; }
@keyframes float { 0% { transform: translateY(0px); } 50% { transform: translateY(-20px); } 100% { transform: translateY(0px); } }

.hanging-stars { position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: 1; pointer-events: none; }
.hanging-item { position: absolute; top: 0; display: flex; flex-direction: column; align-items: center; transform-origin: top center; animation: swing 4s ease-in-out infinite alternate; }
.item-1 { left: 10vw; animation-delay: 0s; } .item-2 { left: 85vw; animation-delay: 1s; } .item-3 { left: 25vw; animation-delay: 2s; } .item-4 { left: 75vw; animation-delay: 0.5s; }
.thread { width: 2px; background: linear-gradient(to bottom, rgba(255,255,255,0.8), rgba(255,235,150,0.2)); box-shadow: 0 0 5px rgba(255,235,150,0.5); }
.item-1 .thread { height: 15vh; } .item-2 .thread { height: 25vh; } .item-3 .thread { height: 10vh; } .item-4 .thread { height: 30vh; }
.star-glow { color: #FFF5B8; font-size: 24px; margin-top: -5px; text-shadow: 0 0 10px #FFD166, 0 0 20px #FFD166; animation: twinkle 2s ease-in-out infinite alternate; }
.item-2 .star-glow, .item-4 .star-glow { font-size: 18px; } .item-3 .star-glow { font-size: 30px; }
@keyframes swing { 0% { transform: rotate(-8deg); } 100% { transform: rotate(8deg); } }
@keyframes twinkle { 0% { opacity: 0.6; transform: scale(0.9); } 100% { opacity: 1; transform: scale(1.1); } }

.path-container { position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: 0; pointer-events: none; overflow: hidden; }
.road { position: absolute; bottom: -20vh; right: -20vw; width: 150vw; height: 120px; background: #FFD166; transform: rotate(-35deg); transform-origin: bottom right; box-shadow: 0 10px 30px rgba(255, 209, 102, 0.4); }
.road-line { position: absolute; top: 50%; left: 0; width: 100%; height: 6px; background: repeating-linear-gradient(to right, white 0, white 30px, transparent 30px, transparent 60px); transform: translateY(-50%); opacity: 0.9; }
.offer-letter { position: absolute; top: 15%; left: 10%; background: white; padding: 20px 30px; border-radius: 16px; display: flex; align-items: center; gap: 15px; box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1), 0 0 0 4px #FFD166; animation: float-letter 3s ease-in-out infinite alternate; }
.envelope-icon { font-size: 40px; }
.letter-content { display: flex; flex-direction: column; }
.letter-content .title { font-size: 20px; font-weight: 900; color: #FF6B6B; }
.letter-content .sub { font-size: 12px; color: #888; letter-spacing: 1px; }
@keyframes float-letter { 0% { transform: translateY(0px) rotate(-2deg); } 100% { transform: translateY(-20px) rotate(2deg); } }

/* ================= 3. 右上角控制栏 ================= */
.top-controls { position: fixed; top: 25px; right: 30px; display: flex; gap: 12px; z-index: 10; }
.ctrl-btn { padding: 10px 18px; border-radius: 30px; cursor: pointer; font-weight: bold; font-size: 14px; transition: all 0.3s ease; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
.theme-dark .ctrl-btn { background: rgba(255, 255, 255, 0.1); color: #fff; border: 1px solid rgba(255, 255, 255, 0.2); }
.theme-dark .ctrl-btn:hover { background: rgba(255, 255, 255, 0.2); box-shadow: 0 0 15px rgba(255, 255, 255, 0.3); }
.theme-light .ctrl-btn { background: white; color: #FF6B6B; border: none; }
.theme-light .ctrl-btn:hover { background: #FF6B6B; color: white; box-shadow: 0 4px 15px rgba(255, 107, 107, 0.4); }

/* ================= 4. 报告卡片主体 ================= */
.report-container {
  position: relative;
  z-index: 2;
  width: 90vw;
  max-width: 900px;
  border-radius: 24px;
  padding: 36px 40px;
  display: flex;
  flex-direction: column;
  gap: 24px;
  transition: all 0.5s ease;
}
.theme-dark .report-container {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(15px);
  -webkit-backdrop-filter: blur(15px);
  border: 1px solid rgba(0, 242, 254, 0.2);
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.6);
}
.theme-light .report-container {
  background: rgba(255, 255, 255, 0.9);
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.1), 0 0 0 4px rgba(255, 209, 102, 0.3);
}

.report-title { text-align: center; font-size: 32px; margin: 0; font-weight: 900; }
.theme-dark .report-title { color: #00f2fe; text-shadow: 0 0 15px rgba(0, 242, 254, 0.4); }
.theme-light .report-title { color: #FF6B6B; }

/* ================= 5. 顶部雷达图区域 ================= */
.top-radar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
  padding: 25px 20px;
  border-radius: 18px;
}
.theme-dark .top-radar-section { background: rgba(0, 0, 0, 0.2); }
.theme-light .top-radar-section { background: #f8fafc; }

/* 雷达图容器 */
.chart-box {
  width: 100%;
  max-width: 480px;
  height: 320px;
}

/* 四个维度具体分数卡片 */
.dimensions-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  width: 100%;
  max-width: 680px;
}
.dim-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 12px 8px;
  border-radius: 14px;
  transition: transform 0.2s;
}
.dim-card:hover { transform: translateY(-3px); }
.theme-dark .dim-card { background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(0, 242, 254, 0.15); }
.theme-light .dim-card { background: white; box-shadow: 0 4px 12px rgba(0,0,0,0.05); border: 1px solid #f0f0f0; }

.dim-val {
  font-size: 26px;
  font-weight: 900;
  line-height: 1.1;
}
.theme-dark .dim-val { color: #00f2fe; }
.theme-light .dim-val { color: #409EFF; }

.dim-name {
  font-size: 12px;
  margin-top: 5px;
  font-weight: bold;
}
.theme-dark .dim-name { color: #a0aab5; }
.theme-light .dim-name { color: #666; }

/* 总分展示条 */
.total-score-bar {
  display: flex;
  align-items: baseline;
  justify-content: center;
  gap: 10px;
  padding: 10px 30px;
  border-radius: 30px;
}
.theme-dark .total-score-bar { background: rgba(0, 242, 254, 0.1); border: 1px solid rgba(0, 242, 254, 0.3); }
.theme-light .total-score-bar { background: #FFF5B8; border: 2px solid #FFD166; }

.total-label { font-size: 16px; font-weight: bold; }
.theme-dark .total-label { color: #a0aab5; }
.theme-light .total-label { color: #d68a00; }

.total-num {
  font-size: 46px;
  font-weight: 900;
  line-height: 1;
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.theme-dark .total-num { background-image: linear-gradient(135deg, #00f2fe, #4facfe); }
.theme-light .total-num { background-image: linear-gradient(135deg, #FF6B6B, #e6a23c); }

.total-unit { font-size: 16px; font-weight: bold; }
.theme-dark .total-unit { color: #00f2fe; }
.theme-light .total-unit { color: #d68a00; }

/* ================= 6. 详情区块 ================= */
.details {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.section {
  padding: 24px;
  border-radius: 16px;
  transition: all 0.3s;
}
.theme-dark .section { background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.05); }
.theme-light .section { background: white; box-shadow: 0 4px 15px rgba(0, 0, 0, 0.04); }

.section h3 { margin: 0 0 15px 0; font-size: 18px; display: flex; align-items: center; gap: 8px; }
.theme-dark .section h3 { color: #fff; }
.theme-light .section h3 { color: #333; }

.section ul { padding-left: 20px; margin: 0; display: flex; flex-direction: column; gap: 10px; }
.section li { line-height: 1.6; font-size: 15px; }
.theme-dark .section li { color: #a0aab5; }
.theme-light .section li { color: #555; }

.highlight { border-top: 4px solid #67C23A; }
.weakness { border-top: 4px solid #F56C6C; }
.suggestion { border-top: 4px solid #E6A23C; grid-column: span 2; }

/* ================= 7. 底部操作按钮 ================= */
.actions { display: flex; justify-content: center; margin-top: 10px; }

.retry-btn {
  padding: 14px 50px;
  border: none;
  border-radius: 30px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s;
}
.theme-dark .retry-btn {
  background: linear-gradient(45deg, #00f2fe, #4facfe);
  color: #000;
  box-shadow: 0 0 15px rgba(0, 242, 254, 0.4);
}
.theme-dark .retry-btn:hover { transform: translateY(-3px); box-shadow: 0 0 25px rgba(0, 242, 254, 0.7); }

.theme-light .retry-btn {
  background: #FF6B6B;
  color: white;
  box-shadow: 0 6px 20px rgba(255, 107, 107, 0.4);
}
.theme-light .retry-btn:hover { transform: translateY(-3px); box-shadow: 0 8px 25px rgba(255, 107, 107, 0.6); }

.empty-state {
  position: relative;
  z-index: 2;
  text-align: center;
  color: #888;
  margin-top: 20vh;
}
.empty-state p { font-size: 18px; margin-bottom: 20px; }

/* 移动端自适应 */
@media (max-width: 768px) {
  .dimensions-grid { grid-template-columns: repeat(2, 1fr); }
  .details { grid-template-columns: 1fr; }
  .suggestion { grid-column: span 1; }
  .report-container { padding: 24px 20px; }
}
</style>