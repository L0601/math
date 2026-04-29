<template>
  <div class="timeline-view">
    <!-- 顶部导航 -->
    <el-header class="header">
      <div class="header-content">
        <h1>Math-Chronicle 数林史话</h1>
      </div>
    </el-header>

    <div class="container">
      <h1 class="page-title">数学史时光长河 Mathematics Timeline</h1>
      <p class="subtitle">从古希腊到现代，探索数学文明的演进历程</p>

      <!-- 时间轴图表 -->
      <div ref="chartRef" class="chart-container" v-loading="loading"></div>

      <!-- 说明 -->
      <el-card class="info-card">
        <p>💡 <strong>使用提示：</strong></p>
        <ul>
          <li>横轴为时间（年份），纵轴为数学家数量</li>
          <li>鼠标悬停查看具体数据</li>
          <li>点击数据点可以筛选该时期的数学家</li>
        </ul>
      </el-card>

      <!-- 返回按钮 -->
      <div class="actions">
        <el-button type="primary" @click="goToList">返回列表</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { getMathematiciansList } from '../api/mathematician'

const router = useRouter()
const activeMenu = ref('/timeline')
const chartRef = ref(null)
const loading = ref(false)
let chartInstance = null

// 加载时间轴数据
const loadTimelineData = async () => {
  loading.value = true
  try {
    // 获取所有数据（分页加载）
    const allData = []
    let page = 1
    const limit = 100

    while (true) {
      const response = await getMathematiciansList({ page, limit })
      allData.push(...response.data.data)
      if (allData.length >= response.data.total) break
      page++
      if (page > 50) break // 安全限制
    }

    // 按出生年份分组统计
    const yearMap = new Map()
    allData.forEach(math => {
      if (math.birth_year) {
        const year = math.birth_year
        if (!yearMap.has(year)) {
          yearMap.set(year, [])
        }
        yearMap.get(year).push(math)
      }
    })

    // 转换为图表数据
    const sortedYears = Array.from(yearMap.keys()).sort((a, b) => a - b)
    const chartData = sortedYears.map(year => ({
      year,
      count: yearMap.get(year).length,
      names: yearMap.get(year).map(m => m.name_cn || m.name_en)
    }))

    renderChart(chartData)
  } catch (error) {
    console.error('加载时间轴数据失败:', error)
  } finally {
    loading.value = false
  }
}

// 渲染图表
const renderChart = (data) => {
  if (!chartRef.value) return

  chartInstance = echarts.init(chartRef.value)

  const option = {
    title: {
      text: '数学家出生年份分布',
      left: 'center',
      textStyle: {
        fontSize: 20
      }
    },
    tooltip: {
      trigger: 'axis',
      formatter: (params) => {
        const item = params[0]
        const dataItem = data[item.dataIndex]
        let html = `<strong>${dataItem.year}年</strong><br/>`
        html += `出生数学家：${dataItem.count}人<br/><br/>`
        html += dataItem.names.slice(0, 10).join('<br/>')
        if (dataItem.names.length > 10) {
          html += `<br/>... 等${dataItem.names.length}人`
        }
        return html
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: data.map(d => d.year),
      name: '年份',
      nameLocation: 'middle',
      nameGap: 30,
      axisLabel: {
        rotate: 45,
        interval: Math.floor(data.length / 20) // 自动调整标签间隔
      }
    },
    yAxis: {
      type: 'value',
      name: '数学家数量',
      nameLocation: 'middle',
      nameGap: 50
    },
    series: [
      {
        name: '数学家数量',
        type: 'bar',
        data: data.map(d => d.count),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#409eff' },
            { offset: 1, color: '#67c23a' }
          ])
        },
        emphasis: {
          itemStyle: {
            color: '#f56c6c'
          }
        }
      }
    ],
    dataZoom: [
      {
        type: 'slider',
        start: 0,
        end: 100,
        height: 30,
        bottom: 20
      },
      {
        type: 'inside'
      }
    ]
  }

  chartInstance.setOption(option)

  // 响应式
  window.addEventListener('resize', () => {
    chartInstance?.resize()
  })
}

const goToList = () => {
  router.push('/list')
}

onMounted(() => {
  loadTimelineData()
})

onUnmounted(() => {
  chartInstance?.dispose()
  window.removeEventListener('resize', () => {})
})
</script>

<style scoped>
/* 整体布局 - 柔和三色渐变背景 */
.timeline-view {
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
  color: #2c3e50;
  margin-bottom: 15px;
  letter-spacing: 2px;
  text-shadow: 2px 2px 4px rgba(255, 255, 255, 0.8);
}

.subtitle {
  text-align: center;
  font-size: 18px;
  color: #606266;
  margin-bottom: 40px;
  font-weight: 500;
}

/* 图表容器 */
.chart-container {
  width: 100%;
  height: 600px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 255, 255, 0.95) 100%);
  backdrop-filter: blur(10px);
  border: 2px solid rgba(168, 192, 255, 0.3);
  border-radius: 20px;
  box-shadow: 0 8px 30px rgba(168, 192, 255, 0.2);
  margin-bottom: 30px;
  padding: 20px;
  transition: all 0.4s ease;
}

.chart-container:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 40px rgba(168, 192, 255, 0.3);
  border-color: rgba(168, 192, 255, 0.5);
}

/* 信息卡片 */
.info-card {
  margin-bottom: 30px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 255, 255, 0.95) 100%);
  backdrop-filter: blur(10px);
  border: 2px solid rgba(168, 192, 255, 0.3);
  border-radius: 20px;
  box-shadow: 0 8px 30px rgba(168, 192, 255, 0.2);
  transition: all 0.4s ease;
}

.info-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 35px rgba(168, 192, 255, 0.3);
  border-color: rgba(168, 192, 255, 0.5);
}

.info-card :deep(.el-card__body) {
  padding: 25px;
}

.info-card p {
  margin: 0 0 15px 0;
  font-size: 16px;
  color: #606266;
}

.info-card strong {
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-weight: 600;
}

.info-card ul {
  margin: 10px 0;
  padding-left: 30px;
}

.info-card li {
  margin: 10px 0;
  font-size: 15px;
  color: #606266;
  line-height: 1.6;
}

/* 操作按钮 */
.actions {
  text-align: center;
  margin-top: 20px;
}

.actions :deep(.el-button) {
  padding: 14px 35px;
  font-size: 16px;
  border-radius: 25px;
  font-weight: 600;
  transition: all 0.3s ease;
  border: none;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
}

.actions :deep(.el-button):hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(168, 192, 255, 0.4);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .page-title {
    font-size: 28px;
  }

  .chart-container {
    height: 400px;
  }
}

/* 加载动画 */
.chart-container :deep(.el-loading-mask) {
  background-color: rgba(168, 192, 255, 0.1);
  backdrop-filter: blur(5px);
}

.chart-container :deep(.el-loading-spinner .circular) {
  stroke: #a8c0ff;
}
</style>
