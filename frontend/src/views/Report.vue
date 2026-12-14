<template>
  <div class="report-container" v-if="report">
    <h1>面试评估报告</h1>
    
    <div class="score-header">
      <div class="total-score">
        <span class="num">{{ report.total_score }}</span>
        <span>总分</span>
      </div>
      <div id="radar-chart" style="width: 400px; height: 300px;"></div>
    </div>

    <div class="details">
      <div class="section highlight">
        <h3>✨ 个人亮点</h3>
        <ul><li v-for="item in report.highlights" :key="item">{{ item }}</li></ul>
      </div>
      <div class="section weakness">
        <h3>⚠️ 待改进项</h3>
        <ul><li v-for="item in report.weaknesses" :key="item">{{ item }}</li></ul>
      </div>
      <div class="section suggestion">
        <h3>💡 改进建议</h3>
        <ul><li v-for="item in report.suggestions" :key="item">{{ item }}</li></ul>
      </div>
    </div>
    
    <button class="back-btn" @click="$router.push('/')">返回首页</button>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'

const report = ref(null)

onMounted(() => {
  const dataStr = localStorage.getItem('interview_report')
  if (dataStr) {
    report.value = JSON.parse(dataStr)
    setTimeout(() => {
      initChart()
    }, 100)
  } else {
    alert('没有找到报告数据，请重新面试！')
  }
})

const initChart = () => {
  const chartDom = document.getElementById('radar-chart')
  const myChart = echarts.init(chartDom)
  
  const option = {
    radar: {
      indicator: [
        { name: '技术正确性', max: 100 },
        { name: '知识深度', max: 100 },
        { name: '逻辑严谨性', max: 100 },
        { name: '岗位匹配度', max: 100 }
      ]
    },
    series: [{
      type: 'radar',
      data: [
        {
          value: [
            report.value.dimensions.technical_accuracy,
            report.value.dimensions.knowledge_depth,
            report.value.dimensions.logic,
            report.value.dimensions.job_matching
          ],
          name: '能力评估',
          areaStyle: { color: 'rgba(64, 158, 255, 0.4)' },
          lineStyle: { color: '#409EFF', width: 2 },
          itemStyle: { color: '#409EFF' }
        }
      ]
    }]
  }
  myChart.setOption(option)
}
</script>

<style scoped>
.report-container {
  padding: 40px;
  max-width: 1000px;
  margin: 20px auto;
  background: white;
  border-radius: 16px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
}
h1 {
  text-align: center;
  color: #2c3e50;
  font-size: 32px;
  margin-bottom: 40px;
}
.score-header {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 80px;
  margin-bottom: 40px;
  background: #f8fafc;
  border-radius: 16px;
  padding: 40px;
}
.total-score {
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.num {
  font-size: 100px;
  font-weight: 800;
  background: linear-gradient(135deg, #409EFF, #0056b3);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  line-height: 1;
}
.total-score span:last-child {
  font-size: 20px;
  color: #606266;
  margin-top: 10px;
}
.details {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}
.section {
  background: white;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
  border: 1px solid #ebeef5;
}
.section h3 {
  margin-top: 0;
  margin-bottom: 16px;
  font-size: 18px;
  display: flex;
  align-items: center;
}
.highlight { border-top: 4px solid #67C23A; }
.weakness { border-top: 4px solid #F56C6C; }
.suggestion { border-top: 4px solid #E6A23C; grid-column: span 2; }
ul {
  padding-left: 20px;
  line-height: 2;
  color: #555;
  margin: 0;
}
.back-btn {
  display: block;
  margin: 50px auto 0;
  padding: 12px 40px;
  background: #409EFF;
  color: white;
  border: none;
  border-radius: 30px;
  font-size: 16px;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 4px 15px rgba(64, 158, 255, 0.4);
}
.back-btn:hover {
  background: #66b1ff;
  transform: translateY(-2px);
}
</style>