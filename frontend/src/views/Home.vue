<template>
  <div :class="['home-wrapper', isDarkMode ? 'theme-dark' : 'theme-light']">
    
    <!-- 1. 星空背景 (仅暗黑模式) -->
    <div class="stars-container" v-show="isDarkMode"></div>

    <!-- 2. 星球特效 (仅暗黑模式) -->
    <div class="planets-container" v-show="isDarkMode">
      <div class="planet planet-purple"><div class="ring"></div></div>
      <div class="planet planet-pink"></div>
      <div class="planet planet-dark"></div>
    </div>

    <!-- 3. 多巴胺模式背景：斜向 Offer 之路 -->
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

    <!-- 4. 流苏挂星星 (仅暗黑模式) -->
    <div class="hanging-stars" v-show="isDarkMode">
      <div class="hanging-item item-1"><div class="thread"></div><div class="star-glow">★</div></div>
      <div class="hanging-item item-2"><div class="thread"></div><div class="star-glow">★</div></div>
      <div class="hanging-item item-3"><div class="thread"></div><div class="star-glow">★</div></div>
      <div class="hanging-item item-4"><div class="thread"></div><div class="star-glow">★</div></div>
    </div>

    <!-- 5. 右上角控制栏 -->
    <div class="top-controls">
      <button class="ctrl-btn lang-btn" @click="toggleLang">
        {{ isEnglish ? '中' : 'EN' }}
      </button>
      <button class="ctrl-btn theme-btn" @click="toggleTheme">
        {{ isDarkMode ? (isEnglish ? '☀️ Light' : '☀️ 切换多巴胺风') : (isEnglish ? '🌙 Dark' : '🌙 切换星空风') }}
      </button>
    </div>

    <!-- 6. 内容层 -->
    <div class="content-box">
      <h1 class="main-title">{{ t.title }}</h1>
      <p class="sub-title">{{ isDarkMode ? t.subtitleDark : t.subtitleLight }}</p>
      
      <div class="cards-container">
        <div class="role-card card-java" @click="openDurationModal('java_backend')">
          <div class="icon">☕</div>
          <h2>{{ t.javaTitle }}</h2>
          <p>{{ t.javaDesc }}</p>
          <div class="btn-arrow">{{ t.startBtn }} →</div>
        </div>
        
        <div class="role-card card-web" @click="openDurationModal('web_frontend')">
          <div class="icon">🌐</div>
          <h2>{{ t.webTitle }}</h2>
          <p>{{ t.webDesc }}</p>
          <div class="btn-arrow">{{ t.startBtn }} →</div>
        </div>
      </div>
    </div>

    <!-- ================= 面试时长选择弹窗 ================= -->
    <div class="modal-overlay" v-if="showModal" @click.self="showModal = false">
      <div class="modal-card" :class="isDarkMode ? 'modal-dark' : 'modal-light'">
        
        <!-- 纯 CSS 沙漏动画 -->
        <div class="hourglass-wrapper">
          <div class="hourglass">
            <!-- 沙漏外框 (玻璃) -->
            <div class="glass-top"></div>
            <div class="glass-bottom"></div>
            
            <!-- 上半部沙子 (减少) -->
            <div class="sand-top"></div>
            <!-- 下半部沙子 (增加) -->
            <div class="sand-bottom"></div>
            <!-- 中间流沙线 -->
            <div class="sand-stream"></div>
          </div>
        </div>

        <h2 class="modal-title">{{ t.modalTitle }}</h2>
        <p class="modal-subtitle">{{ t.modalSubtitle }}</p>

        <!-- 时长选项 (5个) -->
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

        <!-- 底部操作按钮 -->
        <div class="modal-actions">
          <button class="btn-cancel" @click="showModal = false">{{ t.cancelBtn }}</button>
          <button class="btn-confirm" @click="confirmStart">{{ t.confirmBtn }}</button>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const isDarkMode = ref(true)
const isEnglish = ref(localStorage.getItem('app_lang') === 'en')

const showModal = ref(false)
const selectedJob = ref('')
const selectedDuration = ref(10) 

const toggleTheme = () => { isDarkMode.value = !isDarkMode.value }
const toggleLang = () => {
  isEnglish.value = !isEnglish.value
  localStorage.setItem('app_lang', isEnglish.value ? 'en' : 'zh')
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
    modalSubtitle: '请选择本次面试的总时长',
    cancelBtn: '取消',
    confirmBtn: '开启面试'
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
    modalTitle: 'Hourglass',
    modalSubtitle: 'Please select the total duration',
    cancelBtn: 'Cancel',
    confirmBtn: 'Start Now'
  }
}

const t = computed(() => isEnglish.value ? dict.en : dict.zh)

const openDurationModal = (jobType) => {
  selectedJob.value = jobType
  showModal.value = true
}

const confirmStart = () => {
  router.push({ 
    path: '/interview', 
    query: { 
      job: selectedJob.value, 
      lang: isEnglish.value ? 'en' : 'zh',
      duration: selectedDuration.value, 
      theme: isDarkMode.value ? 'dark' : 'light' // 新增：把主题也传过去
    } 
  })
  showModal.value = false
}
</script>

<style scoped>
/* ================= 基础布局 ================= */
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

.top-controls { position: absolute; top: 30px; right: 40px; display: flex; gap: 15px; z-index: 10; }
.ctrl-btn { padding: 10px 20px; border-radius: 30px; cursor: pointer; font-weight: bold; font-size: 14px; transition: all 0.3s ease; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
.theme-dark .ctrl-btn { background: rgba(255, 255, 255, 0.1); color: #fff; border: 1px solid rgba(255, 255, 255, 0.2); }
.theme-dark .ctrl-btn:hover { background: rgba(255, 255, 255, 0.2); box-shadow: 0 0 15px rgba(255, 255, 255, 0.3); }
.theme-light .ctrl-btn { background: white; color: #FF6B6B; border: none; }
.theme-light .ctrl-btn:hover { background: #FF6B6B; color: white; box-shadow: 0 4px 15px rgba(255, 107, 107, 0.4); }

.content-box { position: relative; z-index: 3; text-align: center; display: flex; flex-direction: column; align-items: center; }
.main-title { font-size: 48px; font-weight: 900; margin-bottom: 10px; transition: color 0.5s ease; }
.theme-dark .main-title { background: linear-gradient(45deg, #00f2fe, #4facfe, #ff0844); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-shadow: 0 0 20px rgba(79, 172, 254, 0.4); }
.theme-light .main-title { background: linear-gradient(45deg, #FF6B6B, #4ECDC4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.sub-title { font-size: 18px; margin-bottom: 50px; letter-spacing: 2px; transition: color 0.5s ease; }
.theme-dark .sub-title { color: #a0aab5; }
.theme-light .sub-title { color: #666; }

.cards-container { display: flex; gap: 40px; }
.role-card { width: 320px; padding: 40px 30px; border-radius: 24px; cursor: pointer; display: flex; flex-direction: column; align-items: center; position: relative; transition: all 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275); }
.role-card:hover { transform: translateY(-15px) scale(1.05); }
.theme-dark .role-card { background: rgba(255, 255, 255, 0.05); backdrop-filter: blur(15px); -webkit-backdrop-filter: blur(15px); }
.theme-dark .card-java { border: 1px solid rgba(0, 242, 254, 0.3); box-shadow: 0 15px 35px rgba(0, 242, 254, 0.1); }
.theme-dark .card-java:hover { border-color: #00f2fe; box-shadow: 0 15px 35px rgba(0, 242, 254, 0.4); }
.theme-dark .card-web { border: 1px solid rgba(255, 8, 68, 0.3); box-shadow: 0 15px 35px rgba(255, 8, 68, 0.1); }
.theme-dark .card-web:hover { border-color: #ff0844; box-shadow: 0 15px 35px rgba(255, 8, 68, 0.4); }
.theme-dark .role-card h2 { color: #ffffff; }
.theme-dark .role-card p { color: #a0aab5; }
.theme-light .role-card { background: rgba(255, 255, 255, 0.85); box-shadow: 0 15px 35px rgba(0,0,0,0.08); }
.theme-light .card-java { border: 2px solid #FFD166; }
.theme-light .card-java:hover { box-shadow: 0 15px 35px rgba(255, 209, 102, 0.4); }
.theme-light .card-web { border: 2px solid #4ECDC4; }
.theme-light .card-web:hover { box-shadow: 0 15px 35px rgba(78, 205, 196, 0.4); }
.theme-light .role-card h2 { color: #2D3436; }
.theme-light .role-card p { color: #555; }
.icon { font-size: 60px; margin-bottom: 20px; transition: filter 0.3s; }
.theme-dark .icon { filter: drop-shadow(0 0 15px rgba(255,255,255,0.3)); }
.theme-light .icon { filter: drop-shadow(0 4px 10px rgba(0,0,0,0.1)); }
.role-card h2 { font-size: 24px; margin: 0 0 15px 0; letter-spacing: 1px; transition: color 0.3s; }
.role-card p { font-size: 14px; line-height: 1.6; margin-bottom: 30px; flex: 1; transition: color 0.3s; }
.btn-arrow { font-weight: bold; font-size: 16px; padding: 10px 25px; border-radius: 30px; transition: all 0.3s; }
.theme-dark .btn-arrow { background: rgba(255, 255, 255, 0.1); color: white; }
.theme-dark .card-java:hover .btn-arrow { background: #00f2fe; color: #000; box-shadow: 0 0 15px #00f2fe; }
.theme-dark .card-web:hover .btn-arrow { background: #ff0844; color: #fff; box-shadow: 0 0 15px #ff0844; }
.theme-light .btn-arrow { background: #f0f0f0; color: #555; }
.theme-light .card-java:hover .btn-arrow { background: #FFD166; color: white; }
.theme-light .card-web:hover .btn-arrow { background: #4ECDC4; color: white; }

/* ================= 弹窗样式 ================= */
.modal-overlay { position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: rgba(0, 0, 0, 0.4); backdrop-filter: blur(5px); display: flex; justify-content: center; align-items: center; z-index: 100; }
.modal-card { width: 400px; padding: 30px; border-radius: 28px; text-align: center; position: relative; animation: modal-pop 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275); }
@keyframes modal-pop { 0% { transform: scale(0.8); opacity: 0; } 100% { transform: scale(1); opacity: 1; } }
.modal-light { background: #ffffff; box-shadow: 0 20px 40px rgba(0,0,0,0.1), 0 0 0 4px #FFD166; }
.modal-light .modal-title { color: #2D3436; } .modal-light .modal-subtitle { color: #888; }
.modal-light .duration-btn { background: #f4f7f6; border: 2px solid transparent; color: #333; }
.modal-light .duration-btn.active { border-color: #FFD166; background: #FFF5B8; color: #d68a00; }
.modal-dark { background: rgba(27, 39, 53, 0.95); backdrop-filter: blur(20px); border: 1px solid rgba(0, 242, 254, 0.3); box-shadow: 0 20px 40px rgba(0,0,0,0.5), 0 0 20px rgba(0, 242, 254, 0.2); }
.modal-dark .modal-title { color: #fff; } .modal-dark .modal-subtitle { color: #a0aab5; }
.modal-dark .duration-btn { background: rgba(255, 255, 255, 0.05); border: 2px solid transparent; color: #ccc; }
.modal-dark .duration-btn.active { border-color: #00f2fe; background: rgba(0, 242, 254, 0.1); color: #00f2fe; text-shadow: 0 0 10px rgba(0, 242, 254, 0.5); }

/* ================= 沙漏动画核心 ================= */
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

/* 沙漏玻璃外壳 */
.glass-top, .glass-bottom {
  width: 100%;
  height: 40px;
  border: 2px solid rgba(150, 150, 150, 0.4);
  background: rgba(255, 255, 255, 0.1);
  position: relative;
  overflow: hidden;
}
/* 上宽下窄 */
.glass-top {
  clip-path: polygon(0 0, 100% 0, 75% 100%, 25% 100%);
  border-radius: 6px 6px 0 0;
}
/* 上窄下宽 */
.glass-bottom {
  clip-path: polygon(25% 0, 75% 0, 100% 100%, 0 100%);
  border-radius: 0 0 6px 6px;
}

/* 沙子基础样式 */
.sand-top, .sand-bottom {
  position: absolute;
  left: 0;
  width: 100%;
}
/* 沙漏上半部：沙子逐渐变少 */
.sand-top {
  bottom: 0;
  background: #FFD166; /* 白天金黄色的沙 */
  animation: sand-drop 4s infinite linear;
}
/* 沙漏下半部：沙子逐渐变多 */
.sand-bottom {
  bottom: 0;
  height: 0%;
  background: #FFD166;
  animation: sand-fill 4s infinite linear;
}

/* 中间流沙 */
.sand-stream {
  position: absolute;
  top: 40px; /* 从上半部底端开始 */
  left: 50%;
  transform: translateX(-50%);
  width: 2px;
  height: 10px;
  background: #FFD166;
  animation: sand-flow 4s infinite linear;
  box-shadow: 0 0 4px #FFD166;
}

/* 暗黑主题沙漏颜色 */
.modal-dark .sand-top { background: #00f2fe; box-shadow: 0 0 10px #00f2fe; }
.modal-dark .sand-bottom { background: #00f2fe; box-shadow: 0 0 10px #00f2fe; }
.modal-dark .sand-stream { background: #00f2fe; box-shadow: 0 0 8px #00f2fe; }
.modal-dark .glass-top, .modal-dark .glass-bottom { border-color: rgba(0, 242, 254, 0.4); }

/* 沙子流动关键帧 */
@keyframes sand-drop {
  0% { height: 100%; }
  100% { height: 0%; }
}
@keyframes sand-fill {
  0% { height: 0%; }
  100% { height: 100%; }
}
@keyframes sand-flow {
  /* 流沙线条在 0-80% 时间内存在，末尾消失 */
  0% { height: 10px; opacity: 1; }
  85% { height: 10px; opacity: 1; }
  100% { height: 0px; opacity: 0; }
}

.modal-title { font-size: 22px; margin: 0 0 5px; font-weight: bold; }
.modal-subtitle { font-size: 14px; margin-bottom: 25px; }

/* ================= 时长按钮 (5个) ================= */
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
.duration-btn:hover { transform: translateY(-2px); }
.time-num { font-size: 24px; font-weight: 900; line-height: 1; }
.time-unit { font-size: 12px; font-weight: bold; margin-top: 5px; }

/* ================= 底部操作按钮 ================= */
.modal-actions { display: flex; gap: 15px; }
.modal-actions button { flex: 1; padding: 14px; border-radius: 30px; border: none; font-size: 15px; font-weight: bold; cursor: pointer; transition: all 0.2s; }
.btn-cancel { background: #f0f0f0; color: #666; }
.modal-dark .btn-cancel { background: rgba(255, 255, 255, 0.1); color: #ccc; }
.btn-confirm { background: #FF6B6B; color: white; }
.modal-dark .btn-confirm { background: #00f2fe; color: #000; }
.btn-confirm:hover { transform: scale(1.02); box-shadow: 0 4px 15px rgba(255, 107, 107, 0.4); }
.modal-dark .btn-confirm:hover { box-shadow: 0 0 15px #00f2fe; }
</style>