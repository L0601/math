<template>
  <div class="university-detail-view">
    <!-- 顶部导航 -->
    <el-header class="header">
      <div class="header-content">
        <h1>Math-Chronicle 数林史话</h1>
      </div>
    </el-header>

    <div class="container" v-loading="loading">
      <div class="page-header">
        <el-button type="primary" @click="goBack" class="back-btn">
          <el-icon><ArrowLeft /></el-icon>
          返回
        </el-button>
        <h1 class="page-title">各大学数学家分布</h1>
        <p class="subtitle">点击词云中的大学查看详情</p>
      </div>

      <!-- 词云图 -->
      <el-card class="wordcloud-card" shadow="hover">
        <template #header>
          <h3>大学词云（字体大小表示数学家数量）</h3>
        </template>
        <div ref="wordcloudRef" class="wordcloud-chart"></div>
      </el-card>

      <!-- 选中大学的信息 -->
      <el-card class="info-card" v-if="selectedUniversity">
        <template #header>
          <div class="info-header">
            <h3>{{ selectedUniversity }} 的数学家</h3>
            <el-tag type="primary" size="large">共 {{ mathematicians.length }} 位</el-tag>
          </div>
        </template>

        <!-- 数学家列表 -->
        <el-row :gutter="20">
          <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="math in mathematicians" :key="math.id">
            <el-card class="math-card" shadow="hover" @click="goToDetail(math.id)">
              <div class="card-header">
                <el-avatar :size="60" :src="math.image_url">
                  <span class="avatar-text">{{ getFirstWord(math.name_en) }}</span>
                </el-avatar>
              </div>
              <div class="card-body">
                <h4>{{ math.name_cn || math.name_en }}</h4>
                <p class="name-en" v-if="math.name_cn">{{ math.name_en }}</p>
                <p class="years">
                  {{ math.birth_year || '?' }} - {{ math.death_year || '?' }}
                </p>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import 'echarts-wordcloud'
import { getStats, getMathematiciansList } from '../api/mathematician'

const router = useRouter()
const loading = ref(false)
const selectedUniversity = ref('')
const mathematicians = ref([])
const wordcloudRef = ref(null)
const universityStats = ref({})
let wordcloudChart = null

// 加载统计数据
const loadStats = async () => {
  loading.value = true
  try {
    const response = await getStats()
    universityStats.value = response.data.by_university

    // 找到数学家最多的大学作为默认选中
    const sortedUniversities = Object.entries(universityStats.value)
      .sort((a, b) => b[1] - a[1])

    if (sortedUniversities.length > 0) {
      selectedUniversity.value = sortedUniversities[0][0]
      await loadMathematicians(selectedUniversity.value)
    }

    // 渲染词云
    renderWordcloud()
  } catch (error) {
    console.error('加载数据失败:', error)
  } finally {
    loading.value = false
  }
}

// 加载某个大学的数学家
const loadMathematicians = async (universityName) => {
  try {
    const response = await getMathematiciansList({
      university: universityName,
      limit: 100,
      page: 1
    })
    mathematicians.value = response.data.data
  } catch (error) {
    console.error('加载数学家失败:', error)
  }
}

// 渲染词云图
const renderWordcloud = () => {
  if (!wordcloudRef.value || Object.keys(universityStats.value).length === 0) return

  wordcloudChart = echarts.init(wordcloudRef.value)

  // 准备词云数据
  const wordcloudData = Object.entries(universityStats.value).map(([name, count]) => ({
    name,
    value: count
  }))

  const option = {
    tooltip: {
      show: true,
      formatter: (params) => {
        return `${params.name}: ${params.value}位数学家`
      }
    },
    series: [{
      type: 'wordCloud',
      gridSize: 8,
      sizeRange: [16, 80],
      rotationRange: [0, 0],
      shape: 'circle',
      width: '100%',
      height: '100%',
      drawOutOfBound: false,
      textStyle: {
        fontFamily: 'sans-serif',
        fontWeight: 'bold',
        color: function (params) {
          // 选中的大学显示为蓝色，其他随机颜色
          if (params.name === selectedUniversity.value) {
            return '#409eff'
          }
          const colors = ['#67c23a', '#e6a23c', '#f56c6c', '#909399', '#5470c6']
          return colors[Math.floor(Math.random() * colors.length)]
        }
      },
      emphasis: {
        focus: 'self',
        textStyle: {
          textShadowBlur: 10,
          textShadowColor: '#333',
          fontSize: undefined
        }
      },
      data: wordcloudData
    }]
  }

  wordcloudChart.setOption(option)

  // 点击词云更新选中的大学
  wordcloudChart.on('click', async (params) => {
    selectedUniversity.value = params.name
    loading.value = true
    await loadMathematicians(params.name)
    loading.value = false

    // 重新渲染词云以更新颜色
    renderWordcloud()
  })
}

// 获取名字的第一个单词
const getFirstWord = (name) => {
  if (!name) return '?'
  const withoutComma = name.split(',')[0].trim()
  const firstWord = withoutComma.split(' ')[0]
  return firstWord
}

const goBack = () => {
  router.push('/')
}

const goToDetail = (id) => {
  router.push(`/mathematician/${id}`)
}

onMounted(() => {
  loadStats()
  window.addEventListener('resize', () => {
    wordcloudChart?.resize()
  })
})

onUnmounted(() => {
  wordcloudChart?.dispose()
  window.removeEventListener('resize', () => {})
})
</script>

<style scoped>
/* 整体布局 - 柔和三色渐变背景 */
.university-detail-view {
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

/* 页面头部 */
.page-header {
  text-align: center;
  margin-bottom: 40px;
  position: relative;
}

.back-btn {
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  border: none;
  padding: 12px 25px;
  border-radius: 25px;
  font-weight: 600;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(168, 192, 255, 0.3);
}

.back-btn:hover {
  transform: translateY(-50%) translateY(-3px);
  box-shadow: 0 8px 25px rgba(168, 192, 255, 0.4);
}

.page-title {
  font-size: 40px;
  font-weight: bold;
  color: #2c3e50;
  margin: 0 0 15px 0;
  letter-spacing: 2px;
  text-shadow: 2px 2px 4px rgba(255, 255, 255, 0.8);
}

.subtitle {
  font-size: 18px;
  color: #606266;
  margin: 0;
  font-weight: 500;
}

/* 词云卡片 */
.wordcloud-card {
  margin-bottom: 30px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 255, 255, 0.95) 100%);
  backdrop-filter: blur(10px);
  border: 2px solid rgba(168, 192, 255, 0.3);
  border-radius: 20px;
  box-shadow: 0 8px 30px rgba(168, 192, 255, 0.2);
  transition: all 0.4s ease;
  overflow: hidden;
}

.wordcloud-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 40px rgba(168, 192, 255, 0.3);
  border-color: rgba(168, 192, 255, 0.5);
}

.wordcloud-card :deep(.el-card__header) {
  background: linear-gradient(135deg, rgba(168, 192, 255, 0.1) 0%, rgba(212, 165, 255, 0.1) 50%, rgba(251, 194, 235, 0.1) 100%);
  border-bottom: 2px solid rgba(168, 192, 255, 0.2);
  padding: 20px;
}

.wordcloud-card h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.wordcloud-chart {
  width: 100%;
  height: 500px;
  cursor: pointer;
}

/* 信息卡片 */
.info-card {
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 255, 255, 0.95) 100%);
  backdrop-filter: blur(10px);
  border: 2px solid rgba(168, 192, 255, 0.3);
  border-radius: 20px;
  box-shadow: 0 8px 30px rgba(168, 192, 255, 0.2);
  transition: all 0.4s ease;
  overflow: hidden;
}

.info-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 40px rgba(168, 192, 255, 0.3);
  border-color: rgba(168, 192, 255, 0.5);
}

.info-card :deep(.el-card__header) {
  background: linear-gradient(135deg, rgba(168, 192, 255, 0.1) 0%, rgba(212, 165, 255, 0.1) 50%, rgba(251, 194, 235, 0.1) 100%);
  border-bottom: 2px solid rgba(168, 192, 255, 0.2);
  padding: 20px;
}

.info-card h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.info-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 15px;
}

.info-header :deep(.el-tag) {
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  border: none;
  color: white;
  padding: 8px 20px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 20px;
  box-shadow: 0 4px 15px rgba(168, 192, 255, 0.3);
}

/* 数学家卡片 */
.math-card {
  cursor: pointer;
  margin-bottom: 20px;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  border-radius: 16px;
  overflow: hidden;
  background: white;
  border: 2px solid rgba(168, 192, 255, 0.15);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
  position: relative;
}

.math-card::before {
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

.math-card:hover {
  transform: translateY(-10px) scale(1.02);
  box-shadow: 0 16px 35px rgba(168, 192, 255, 0.3);
  border-color: rgba(168, 192, 255, 0.4);
}

.math-card:hover::before {
  opacity: 1;
  animation: shimmer 1.5s ease-in-out infinite;
}

@keyframes shimmer {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

.card-header {
  text-align: center;
  padding: 20px 15px 10px;
  background: linear-gradient(135deg, rgba(168, 192, 255, 0.1) 0%, rgba(212, 165, 255, 0.1) 50%, rgba(251, 194, 235, 0.1) 100%);
  position: relative;
}

.card-header::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 80px;
  height: 80px;
  background: radial-gradient(circle, rgba(168, 192, 255, 0.3) 0%, transparent 70%);
  border-radius: 50%;
  filter: blur(15px);
}

.card-header :deep(.el-avatar) {
  border: 3px solid white;
  box-shadow: 0 6px 18px rgba(168, 192, 255, 0.3);
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  font-weight: bold;
  color: white;
  position: relative;
  z-index: 1;
  transition: all 0.3s ease;
}

.math-card:hover .card-header :deep(.el-avatar) {
  transform: scale(1.1);
  box-shadow: 0 10px 25px rgba(168, 192, 255, 0.5);
}

.avatar-text {
  font-size: 20px;
}

.card-body {
  padding: 10px 15px 15px;
  text-align: center;
}

.card-body h4 {
  margin: 5px 0;
  font-size: 16px;
  color: #303133;
  font-weight: 600;
  transition: color 0.3s ease;
}

.math-card:hover .card-body h4 {
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.name-en {
  font-size: 12px;
  color: #909399;
  margin: 5px 0;
  font-style: italic;
}

.years {
  font-size: 13px;
  color: #606266;
  margin: 8px 0 0 0;
  font-weight: 500;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .page-title {
    font-size: 28px;
  }

  .back-btn {
    position: static;
    transform: none;
    margin-bottom: 20px;
  }

  .page-header {
    text-align: left;
  }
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
