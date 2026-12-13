<template>
  <div class="home-container">
    <h1>AI 模拟面试平台</h1>
    <p>请选择你要面试的岗位</p>
    
    <div class="cards">
      <div class="card" @click="startInterview('java_backend')">
        <h2>Java 后端工程师</h2>
        <p>考察 Java 基础、多线程、JVM、Spring 框架等</p>
      </div>
      
      <div class="card" @click="startInterview('web_frontend')">
        <h2>Web 前端工程师</h2>
        <p>考察 HTML/CSS、JavaScript、Vue/React、浏览器原理等</p>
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
.home-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 100px;
}
.cards {
  display: flex;
  gap: 40px;
  margin-top: 40px;
}
.card {
  background: white;
  padding: 40px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  cursor: pointer;
  transition: transform 0.2s;
  width: 250px;
  text-align: center;
}
.card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.15);
}
</style>