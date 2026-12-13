<template>
  <div class="home-wrapper">
    <!-- 星空背景层 -->
    <div class="stars-container">
      <div class="star star-1"></div>
      <div class="star star-2"></div>
      <div class="star star-3"></div>
      <!-- 流星已删除 -->
    </div>

    <!-- 流苏挂星星层 -->
    <div class="hanging-stars">
      <!-- 第一颗：左上角，流苏长 -->
      <div class="hanging-item item-1">
        <div class="thread"></div>
        <div class="star-glow">★</div>
      </div>
      <!-- 第二颗：右上角，流苏短 -->
      <div class="hanging-item item-2">
        <div class="thread"></div>
        <div class="star-glow">★</div>
      </div>
      <!-- 第三颗：中上偏左，流苏中等 -->
      <div class="hanging-item item-3">
        <div class="thread"></div>
        <div class="star-glow">★</div>
      </div>
      <!-- 第四颗：中上偏右，流苏最长 -->
      <div class="hanging-item item-4">
        <div class="thread"></div>
        <div class="star-glow">★</div>
      </div>
    </div>

    <!-- 内容层 -->
    <div class="content-box">
      <h1 class="main-title">✨ AI 模拟面试平台 ✨</h1>
      <p class="sub-title">准备好探索你的职业宇宙了吗？请选择面试岗位</p>
      
      <div class="cards-container">
        <!-- Java 后端卡片 -->
        <div class="role-card card-java" @click="startInterview('java_backend')">
          <div class="icon">☕</div>
          <h2>Java 后端工程师</h2>
          <p>考察 Java 基础、多线程、JVM、Spring 框架等核心知识</p>
          <div class="btn-arrow">开始面试 →</div>
        </div>
        
        <!-- Web 前端卡片 -->
        <div class="role-card card-web" @click="startInterview('web_frontend')">
          <div class="icon">🌐</div>
          <h2>Web 前端工程师</h2>
          <p>考察 HTML/CSS、JavaScript、Vue/React、浏览器原理等</p>
          <div class="btn-arrow">开始面试 →</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const startInterview = (jobType) => {
  router.push({ path: '/interview', query: { job: jobType } })
}
</script>

<style scoped>
/* 1. 外层深空背景 */
.home-wrapper {
  width: 100vw;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: radial-gradient(ellipse at bottom, #1B2735 0%, #090A0F 100%);
  margin: 0;
  padding: 0;
  overflow: hidden;
  position: relative;
}

/* ================= 星空特效 ================= */
.stars-container {
  position: absolute;
  top: 0; left: 0; width: 100%; height: 100%;
  overflow: hidden;
  z-index: 1;
}

.stars-container::before,
.stars-container::after {
  content: "";
  position: absolute;
  top: 0; left: 0; width: 200%; height: 200%;
  background-image: 
    radial-gradient(2px 2px at 20px 30px, #eee, rgba(0,0,0,0)),
    radial-gradient(2px 2px at 40px 70px, #fff, rgba(0,0,0,0)),
    radial-gradient(2px 2px at 50px 160px, #ddd, rgba(0,0,0,0)),
    radial-gradient(2px 2px at 90px 40px, #fff, rgba(0,0,0,0)),
    radial-gradient(2px 2px at 130px 80px, #fff, rgba(0,0,0,0)),
    radial-gradient(2px 2px at 160px 120px, #ddd, rgba(0,0,0,0));
  background-repeat: repeat;
  background-size: 200px 200px;
  animation: stars-animation 100s linear infinite;
  opacity: 0.8;
}
.stars-container::after {
  background-size: 300px 300px;
  animation: stars-animation 150s linear infinite;
  opacity: 0.5;
}

@keyframes stars-animation {
  0% { transform: translateY(0); }
  100% { transform: translateY(-50%); }
}

/* ================= 流苏挂星星特效 ================= */
.hanging-stars {
  position: absolute;
  top: 0; left: 0; width: 100%; height: 100%;
  z-index: 2;
  pointer-events: none; /* 穿透点击，不挡卡片 */
}

.hanging-item {
  position: absolute;
  top: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  transform-origin: top center; /* 以顶部为圆心摇摆 */
  animation: swing 4s ease-in-out infinite alternate;
}

/* 四个挂件的位置与流苏长度 */
.item-1 { left: 10vw; animation-delay: 0s; }
.item-2 { left: 85vw; animation-delay: 1s; }
.item-3 { left: 25vw; animation-delay: 2s; }
.item-4 { left: 75vw; animation-delay: 0.5s; }

/* 流苏线 */
.thread {
  width: 2px;
  background: linear-gradient(to bottom, rgba(255,255,255,0.8), rgba(255,235,150,0.2));
  box-shadow: 0 0 5px rgba(255,235,150,0.5);
}
.item-1 .thread { height: 15vh; }
.item-2 .thread { height: 25vh; }
.item-3 .thread { height: 10vh; }
.item-4 .thread { height: 30vh; }

/* 淡黄色星星本体 */
.star-glow {
  color: #FFF5B8; /* 明亮淡黄 */
  font-size: 24px;
  margin-top: -5px; /* 贴合流苏 */
  text-shadow: 0 0 10px #FFD166, 0 0 20px #FFD166;
  animation: twinkle 2s ease-in-out infinite alternate; /* 独立闪烁动画 */
}
.item-2 .star-glow, .item-4 .star-glow { font-size: 18px; } /* 区分大小 */
.item-3 .star-glow { font-size: 30px; }

/* 摇摆动画 */
@keyframes swing {
  0% { transform: rotate(-8deg); }
  100% { transform: rotate(8deg); }
}

/* 星星闪烁动画 */
@keyframes twinkle {
  0% { opacity: 0.6; transform: scale(0.9); }
  100% { opacity: 1; transform: scale(1.1); }
}

/* ================= 内容层样式 ================= */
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
  background: linear-gradient(45deg, #00f2fe, #4facfe, #ff0844);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  text-shadow: 0 0 20px rgba(79, 172, 254, 0.4);
}

.sub-title {
  color: #a0aab5;
  font-size: 18px;
  margin-bottom: 50px;
  letter-spacing: 2px;
}

/* 卡片容器 */
.cards-container {
  display: flex;
  gap: 40px;
}

/* 玻璃拟态卡片 */
.role-card {
  width: 320px;
  padding: 40px 30px;
  border-radius: 24px;
  cursor: pointer;
  transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(15px);
  -webkit-backdrop-filter: blur(15px);
}

.role-card:hover {
  transform: translateY(-15px) scale(1.05);
}

.card-java {
  border: 1px solid rgba(0, 242, 254, 0.3);
  box-shadow: 0 15px 35px rgba(0, 242, 254, 0.1);
}
.card-java:hover {
  border-color: #00f2fe;
  box-shadow: 0 15px 35px rgba(0, 242, 254, 0.4);
}

.card-web {
  border: 1px solid rgba(255, 8, 68, 0.3);
  box-shadow: 0 15px 35px rgba(255, 8, 68, 0.1);
}
.card-web:hover {
  border-color: #ff0844;
  box-shadow: 0 15px 35px rgba(255, 8, 68, 0.4);
}

.icon {
  font-size: 60px;
  margin-bottom: 20px;
  filter: drop-shadow(0 0 15px rgba(255,255,255,0.3));
}

.role-card h2 {
  font-size: 24px;
  color: #ffffff;
  margin: 0 0 15px 0;
  letter-spacing: 1px;
}

.role-card p {
  font-size: 14px;
  color: #a0aab5;
  line-height: 1.6;
  margin-bottom: 30px;
  flex: 1;
}

.btn-arrow {
  font-weight: bold;
  font-size: 16px;
  padding: 10px 25px;
  border-radius: 30px;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  transition: all 0.3s;
}

.card-java:hover .btn-arrow {
  background: #00f2fe;
  color: #000;
  box-shadow: 0 0 15px #00f2fe;
}

.card-web:hover .btn-arrow {
  background: #ff0844;
  color: #fff;
  box-shadow: 0 0 15px #ff0844;
}
</style>