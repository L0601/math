<template>
  <div class="stats-view">
    <!-- 顶部导航 -->
    <el-header class="header">
      <div class="header-content">
        <h1>Math-Chronicle 数林史话</h1>
      </div>
    </el-header>

    <div class="container" v-loading="loading">
      <h1 class="page-title">数据统计 Statistics</h1>

      <el-row :gutter="20">
        <!-- 总体统计 -->
        <el-col :span="24">
          <el-card class="stat-card">
            <div class="stat-item">
              <h2>{{ stats.total_mathematicians || 0 }}</h2>
              <p>数学家总数</p>
            </div>
          </el-card>
        </el-col>

        <!-- 按世纪统计图表 -->
        <el-col :span="12">
          <el-card class="chart-card">
            <template #header>
              <h3>按世纪分布</h3>
            </template>
            <div ref="centuryChartRef" class="chart"></div>
          </el-card>
        </el-col>

        <!-- 按国家统计图表 -->
        <el-col :span="12">
          <el-card class="chart-card">
            <template #header>
              <h3>按国家分布（Top 16）</h3>
            </template>
            <div ref="countryChartRef" class="chart"></div>
          </el-card>
        </el-col>

        <!-- 按大学统计图表 -->
        <el-col :span="12">
          <el-card class="chart-card">
            <template #header>
              <h3>按大学分布（Top 10）</h3>
            </template>
            <div ref="universityChartRef" class="chart"></div>
          </el-card>
        </el-col>

        <!-- 性别比例统计 -->
        <el-col :span="12">
          <el-card class="chart-card">
            <template #header>
              <h3>性别比例分析</h3>
            </template>
            <div ref="genderChartRef" class="chart"></div>
          </el-card>
        </el-col>

        <!-- 研究领域统计 -->
        <el-col :span="12">
          <el-card class="chart-card">
            <template #header>
              <h3>研究领域分布（Top 20）</h3>
            </template>
            <div ref="researchAreaChartRef" class="chart"></div>
          </el-card>
        </el-col>
      </el-row>

      <div class="actions">
        <el-button type="primary" @click="goToList">返回列表</el-button>
        <el-button type="success" @click="goToAIChat">AI助手</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { getStats } from '../api/mathematician'

const router = useRouter()
const activeMenu = ref('/stats')
const loading = ref(false)
const stats = ref({})

const centuryChartRef = ref(null)
const countryChartRef = ref(null)
const universityChartRef = ref(null)
const genderChartRef = ref(null)
const researchAreaChartRef = ref(null)

let centuryChart = null
let countryChart = null
let universityChart = null
let genderChart = null
let researchAreaChart = null

// 加载统计数据
const loadStats = async () => {
  loading.value = true
  try {
    const response = await getStats()
    stats.value = response.data

    // 渲染图表
    renderCenturyChart(stats.value.by_century)
    renderCountryChart(stats.value.by_country)
    renderUniversityChart(stats.value.by_university)
    renderGenderChart(stats.value.by_gender)
    renderResearchAreaChart(stats.value.by_research_area)
  } catch (error) {
    console.error('加载统计数据失败:', error)
  } finally {
    loading.value = false
  }
}

// 格式化世纪显示
const formatCentury = (century) => {
  if (!century) return ''
  if (century < 0) {
    return `公元前${Math.abs(century)}世纪`
  }
  return `${century}世纪`
}

// 渲染世纪分布图
const renderCenturyChart = (data) => {
  if (!centuryChartRef.value) return

  centuryChart = echarts.init(centuryChartRef.value)

  const centuries = Object.keys(data).map(Number).sort((a, b) => a - b)
  const counts = centuries.map(c => data[c])

  centuryChart.setOption({
    tooltip: {
      trigger: 'axis'
    },
    xAxis: {
      type: 'category',
      data: centuries.map(c => formatCentury(c)),
      axisLabel: {
        rotate: 45
      }
    },
    yAxis: {
      type: 'value',
      name: '数量'
    },
    series: [
      {
        type: 'line',
        data: counts,
        smooth: true,
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(64, 158, 255, 0.5)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.1)' }
          ])
        },
        itemStyle: {
          color: '#409eff'
        }
      }
    ]
  })
}

// 渲染国家分布图
const renderCountryChart = (data) => {
  if (!countryChartRef.value) return

  countryChart = echarts.init(countryChartRef.value)

  const countries = Object.keys(data)
  const counts = Object.values(data)

  countryChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    xAxis: {
      type: 'value'
    },
    yAxis: {
      type: 'category',
      data: countries
    },
    series: [
      {
        type: 'bar',
        data: counts,
        itemStyle: {
          color: '#67c23a'
        }
      }
    ]
  })
}

// 渲染大学分布图
const renderUniversityChart = (data) => {
  if (!universityChartRef.value) return

  universityChart = echarts.init(universityChartRef.value)

  const universities = Object.keys(data)
  const counts = Object.values(data)

  universityChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    xAxis: {
      type: 'value'
    },
    yAxis: {
      type: 'category',
      data: universities,
      axisLabel: {
        interval: 0,
        formatter: (value) => {
          // 如果大学名称太长，进行截断
          return value.length > 10 ? value.substring(0, 10) + '...' : value
        }
      }
    },
    series: [
      {
        type: 'bar',
        data: counts,
        itemStyle: {
          color: '#e6a23c'
        }
      }
    ]
  })
}

// 渲染性别比例图
const renderGenderChart = (data) => {
  if (!genderChartRef.value || !data) return

  genderChart = echarts.init(genderChartRef.value)

  const chartData = Object.entries(data).map(([key, value]) => ({
    name: key,
    value
  }))

  genderChart.setOption({
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 'left'
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        data: chartData,
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        },
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 20,
            fontWeight: 'bold'
          }
        }
      }
    ]
  })
}

// 渲染研究领域分布图
const renderResearchAreaChart = (data) => {
  if (!researchAreaChartRef.value || !data) return

  researchAreaChart = echarts.init(researchAreaChartRef.value)

  const areas = Object.keys(data)
  const counts = Object.values(data)

  researchAreaChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    xAxis: {
      type: 'value'
    },
    yAxis: {
      type: 'category',
      data: areas,
      axisLabel: {
        interval: 0,
        formatter: (value) => {
          return value.length > 12 ? value.substring(0, 12) + '...' : value
        }
      }
    },
    series: [
      {
        type: 'bar',
        data: counts,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#83bff6' },
            { offset: 0.5, color: '#188df0' },
            { offset: 1, color: '#188df0' }
          ])
        }
      }
    ],
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    }
  })
}

const goToList = () => {
  router.push('/list')
}

const goToAIChat = () => {
  router.push('/ai-chat')
}

onMounted(() => {
  loadStats()
  window.addEventListener('resize', () => {
    centuryChart?.resize()
    countryChart?.resize()
    universityChart?.resize()
    genderChart?.resize()
    researchAreaChart?.resize()
  })
})

onUnmounted(() => {
  centuryChart?.dispose()
  countryChart?.dispose()
  universityChart?.dispose()
  genderChart?.dispose()
  researchAreaChart?.dispose()
  window.removeEventListener('resize', () => {})
})
</script>

<style scoped>
/* 整体布局 - 柔和三色渐变背景 */
.stats-view {
  min-height: 100vh;
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 50%, #fbc2eb 100%);
  background-attachment: fixed;
  animation: fadeIn 0.6s ease-in;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

/* 顶部导航 */
.header {
  background: rgba(255, 255, 255, 0.95);
  box-shadow: 0 2px 20px rgba(0, 0, 0, 0.08);
  backdrop-filter: blur(20px);
  margin-bottom: 30px;
  padding: 20px 0 !important;
  height: auto;
  border-bottom: 1px solid rgba(168, 192, 255, 0.2);
}

.header-content {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header h1 {
  font-size: 28px;
  margin: 0;
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 50%, #fbc2eb 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-weight: bold;
  letter-spacing: 1px;
}

/* 主容器 */
.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px 40px;
  animation: slideUp 0.6s ease-out;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 页面标题 */
.page-title {
  text-align: center;
  font-size: 40px;
  font-weight: bold;
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 50%, #fbc2eb 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 40px;
  letter-spacing: 2px;
  position: relative;
  padding-bottom: 20px;
}

.page-title::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 100px;
  height: 4px;
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 50%, #fbc2eb 100%);
  border-radius: 2px;
}

/* 统计卡片 */
.stat-card {
  margin-bottom: 20px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 255, 255, 0.95) 100%);
  backdrop-filter: blur(10px);
  border: 2px solid rgba(168, 192, 255, 0.3);
  border-radius: 20px;
  box-shadow: 0 8px 30px rgba(168, 192, 255, 0.2);
  transition: all 0.4s ease;
  overflow: hidden;
  position: relative;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(120deg, transparent 0%, rgba(168, 192, 255, 0.1) 50%, transparent 100%);
  opacity: 0;
  transition: opacity 0.4s ease;
}

.stat-card:hover {
  transform: translateY(-10px);
  box-shadow: 0 16px 45px rgba(168, 192, 255, 0.35);
  border-color: rgba(168, 192, 255, 0.5);
}

.stat-card:hover::before {
  opacity: 1;
  animation: shimmer 2s ease-in-out infinite;
}

@keyframes shimmer {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

.stat-item {
  text-align: center;
  padding: 30px;
  position: relative;
  z-index: 1;
}

.stat-item h2 {
  font-size: 64px;
  font-weight: bold;
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0;
  animation: numberPulse 2s ease-in-out infinite;
}

@keyframes numberPulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.05);
  }
}

.stat-item p {
  font-size: 20px;
  color: #606266;
  margin: 15px 0 0;
  font-weight: 600;
}

/* 图表卡片 */
.chart-card {
  margin-bottom: 20px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 255, 255, 0.95) 100%);
  backdrop-filter: blur(10px);
  border: 2px solid rgba(168, 192, 255, 0.3);
  border-radius: 20px;
  box-shadow: 0 8px 30px rgba(168, 192, 255, 0.2);
  transition: all 0.4s ease;
  overflow: hidden;
}

.chart-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 40px rgba(168, 192, 255, 0.3);
  border-color: rgba(168, 192, 255, 0.5);
}

.chart-card :deep(.el-card__header) {
  background: linear-gradient(135deg, rgba(168, 192, 255, 0.1) 0%, rgba(212, 165, 255, 0.1) 50%, rgba(251, 194, 235, 0.1) 100%);
  border-bottom: 2px solid rgba(168, 192, 255, 0.2);
  padding: 20px;
}

.chart-card h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.chart {
  height: 400px;
  padding: 20px;
}

.chart-small {
  height: 300px;
  padding: 20px;
}

/* 操作按钮 */
.actions {
  text-align: center;
  margin-top: 40px;
  padding-bottom: 20px;
  display: flex;
  gap: 20px;
  justify-content: center;
  flex-wrap: wrap;
}

.actions :deep(.el-button) {
  padding: 14px 35px;
  font-size: 16px;
  border-radius: 25px;
  font-weight: 600;
  transition: all 0.3s ease;
  border: 2px solid transparent;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.actions :deep(.el-button--primary) {
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  border-color: transparent;
}

.actions :deep(.el-button--primary):hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(168, 192, 255, 0.4);
}

.actions :deep(.el-button--success) {
  background: linear-gradient(120deg, #84fab0 0%, #8fd3f4 100%);
  border-color: transparent;
}

.actions :deep(.el-button--success):hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(132, 250, 176, 0.4);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .page-title {
    font-size: 28px;
  }

  .stat-item h2 {
    font-size: 48px;
  }

  .chart {
    height: 300px;
  }

  .actions {
    flex-direction: column;
    align-items: center;
  }

  .actions :deep(.el-button) {
    width: 200px;
  }
}

/* ECharts 样式优化 */
.chart-card :deep(.echarts) {
  transition: all 0.3s ease;
}

/* 加载动画 */
.container :deep(.el-loading-mask) {
  background-color: rgba(168, 192, 255, 0.1);
  backdrop-filter: blur(5px);
}

.container :deep(.el-loading-spinner .circular) {
  stroke: #a8c0ff;
}
</style>
