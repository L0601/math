<template>
  <div class="home-view">
    <!-- 顶部导航 -->
    <el-header class="header">
      <div class="header-content">
        <h1>Math-Chronicle 数林史话</h1>
      </div>
    </el-header>

    <div class="container" v-loading="loading">
      <!-- AI助手大卡片 -->
      <el-card class="ai-card" shadow="hover" @click="goToAIChat">
        <div class="ai-content">
          <div class="ai-icon">🤖</div>
          <div class="ai-text">
            <h2>AI助手 - 智能探索数学家的世界</h2>
            <p>向AI提问关于数学家的任何问题，探索数学史的奥秘</p>
          </div>
          <el-button type="primary" size="large" class="ai-button">
            立即体验
          </el-button>
        </div>
      </el-card>

      <!-- 统计卡片区域 -->
      <el-row :gutter="20" class="stats-cards">
        <!-- 数学家总数 -->
        <el-col :xs="24" :sm="12" :md="12" :lg="8">
          <el-card class="stat-card clickable-card" shadow="hover" @click="goToList">
            <div class="card-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
              📚
            </div>
            <div class="card-content">
              <h3>数学家总数</h3>
              <div class="card-number">{{ stats.total_mathematicians || 0 }}</div>
              <p class="card-desc">探索历史上的数学巨匠</p>
            </div>
          </el-card>
        </el-col>

        <!-- 热门国家 -->
        <el-col :xs="24" :sm="12" :md="12" :lg="8">
          <el-card class="stat-card clickable-card" shadow="hover" @click="goToCountries">
            <div class="card-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
              🌍
            </div>
            <div class="card-content">
              <h3>热门国家</h3>
              <div class="card-list">
                <div v-for="(country, index) in topCountries" :key="index" class="list-item">
                  {{ country.name }} ({{ country.count }})
                </div>
              </div>
              <p class="card-desc">数学家分布地图</p>
            </div>
          </el-card>
        </el-col>

        <!-- 热门大学 -->
        <el-col :xs="24" :sm="12" :md="12" :lg="8">
          <el-card class="stat-card clickable-card" shadow="hover" @click="goToUniversities">
            <div class="card-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
              🎓
            </div>
            <div class="card-content">
              <h3>热门大学</h3>
              <div class="card-list">
                <div v-for="(university, index) in topUniversities" :key="index" class="list-item">
                  {{ university.name }} ({{ university.count }})
                </div>
              </div>
              <p class="card-desc">学术圣地巡礼</p>
            </div>
          </el-card>
        </el-col>

        <!-- 时光长河 -->
        <el-col :xs="24" :sm="12" :md="12" :lg="8">
          <el-card class="stat-card clickable-card" shadow="hover" @click="goToTimeline">
            <div class="card-icon" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
              ⏰
            </div>
            <div class="card-content">
              <h3>时光长河</h3>
              <div class="card-number century-range">{{ centuryRange }}</div>
              <p class="card-desc">穿越数学发展历程</p>
            </div>
          </el-card>
        </el-col>

        <!-- 研究领域 -->
        <el-col :xs="24" :sm="12" :md="12" :lg="8">
          <el-card class="stat-card clickable-card" shadow="hover" @click="goToResearchAreas">
            <div class="card-icon" style="background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);">
              🔬
            </div>
            <div class="card-content">
              <h3>研究领域</h3>
              <div class="card-list">
                <div v-for="(area, index) in topResearchAreas" :key="index" class="list-item">
                  {{ area.name }} ({{ area.count }})
                </div>
              </div>
              <p class="card-desc">数学分支探索</p>
            </div>
          </el-card>
        </el-col>

        <!-- 完整统计 -->
        <el-col :xs="24" :sm="12" :md="12" :lg="8">
          <el-card class="stat-card clickable-card" shadow="hover" @click="goToStats">
            <div class="card-icon" style="background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);">
              📊
            </div>
            <div class="card-content">
              <h3>完整统计</h3>
              <div class="card-number">
                <el-icon><DataAnalysis /></el-icon>
              </div>
              <p class="card-desc">查看详细数据分析</p>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { getStats } from '../api/mathematician'
import { DataAnalysis } from '@element-plus/icons-vue'

const router = useRouter()
const loading = ref(false)
const stats = ref({})

// 计算Top 3国家
const topCountries = computed(() => {
  if (!stats.value.by_country) return []
  const countries = Object.entries(stats.value.by_country)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 3)
    .map(([name, count]) => ({ name, count }))
  return countries
})

// 计算Top 3大学
const topUniversities = computed(() => {
  if (!stats.value.by_university) return []
  const universities = Object.entries(stats.value.by_university)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 3)
    .map(([name, count]) => ({ name, count }))
  return universities
})

// 计算Top 3研究领域
const topResearchAreas = computed(() => {
  if (!stats.value.by_research_area) return []
  const areas = Object.entries(stats.value.by_research_area)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 3)
    .map(([name, count]) => ({ name, count }))
  return areas
})

// 格式化世纪显示
const formatCentury = (century) => {
  if (!century) return ''
  if (century < 0) {
    return `公元前${Math.abs(century)}世纪`
  }
  return `${century}世纪`
}

// 计算世纪跨度
const centuryRange = computed(() => {
  if (!stats.value.by_century) return '-'
  const centuries = Object.keys(stats.value.by_century).map(Number).sort((a, b) => a - b)
  if (centuries.length === 0) return '-'
  const min = centuries[0]
  const max = centuries[centuries.length - 1]
  return `${formatCentury(min)} 至 ${formatCentury(max)}`
})

// 加载统计数据
const loadStats = async () => {
  loading.value = true
  try {
    const response = await getStats()
    stats.value = response.data
  } catch (error) {
    console.error('加载统计数据失败:', error)
  } finally {
    loading.value = false
  }
}

const goToAIChat = () => {
  router.push('/ai-chat')
}

const goToList = () => {
  router.push('/list')
}

const goToTimeline = () => {
  router.push('/timeline')
}

const goToStats = () => {
  router.push('/stats')
}

const goToCountries = () => {
  router.push('/countries')
}

const goToUniversities = () => {
  router.push('/universities')
}

const goToResearchAreas = () => {
  router.push('/research-areas')
}

onMounted(() => {
  loadStats()
})
</script>

<style scoped>
/* 整体布局 - 柔和三色渐变背景 */
.home-view {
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
  margin-bottom: 40px;
  padding: 20px 0 !important;
  height: auto;
  border-bottom: 1px solid rgba(168, 192, 255, 0.2);
}

.header-content {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
  height: 100%;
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

/* AI助手大卡片 */
.ai-card {
  margin-bottom: 30px;
  cursor: pointer;
  transition: all 0.4s ease;
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  border: none;
  border-radius: 20px;
  box-shadow: 0 8px 30px rgba(168, 192, 255, 0.3);
  position: relative;
  overflow: hidden;
}

.ai-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(120deg, transparent 0%, rgba(255, 255, 255, 0.1) 50%, transparent 100%);
  opacity: 0;
  transition: opacity 0.4s ease;
}

.ai-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 16px 45px rgba(168, 192, 255, 0.4);
}

.ai-card:hover::before {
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

.ai-card :deep(.el-card__body) {
  padding: 40px;
  position: relative;
  z-index: 1;
}

.ai-content {
  display: flex;
  align-items: center;
  gap: 30px;
}

.ai-icon {
  font-size: 64px;
  flex-shrink: 0;
  animation: bounce 2s infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-10px);
  }
}

.ai-text {
  flex: 1;
  color: white;
}

.ai-text h2 {
  font-size: 28px;
  margin: 0 0 10px 0;
  font-weight: 600;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.1);
}

.ai-text p {
  font-size: 16px;
  margin: 0;
  opacity: 0.95;
}

.ai-button {
  flex-shrink: 0;
  padding: 16px 32px;
  font-size: 16px;
  background: white;
  color: #7c8fe6;
  border: none;
  font-weight: 600;
  border-radius: 25px;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
}

.ai-button:hover {
  background: rgba(255, 255, 255, 0.95);
  transform: scale(1.05);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2);
}

/* 统计卡片区域 */
.stats-cards {
  margin-top: 20px;
}

.stat-card {
  margin-bottom: 20px;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  height: 220px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 255, 255, 0.95) 100%);
  backdrop-filter: blur(10px);
  border: 2px solid rgba(168, 192, 255, 0.2);
  border-radius: 16px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
  position: relative;
  overflow: hidden;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(120deg, transparent 0%, rgba(168, 192, 255, 0.05) 50%, transparent 100%);
  opacity: 0;
  transition: opacity 0.4s ease;
}

.stat-card.clickable-card {
  cursor: pointer;
}

.stat-card:hover {
  transform: translateY(-8px) scale(1.02);
  box-shadow: 0 12px 30px rgba(168, 192, 255, 0.25);
  border-color: rgba(168, 192, 255, 0.4);
}

.stat-card:hover::before {
  opacity: 1;
}

.stat-card :deep(.el-card__body) {
  padding: 24px;
  height: 100%;
  display: flex;
  flex-direction: column;
  position: relative;
  z-index: 1;
}

.card-icon {
  width: 60px;
  height: 60px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  margin-bottom: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.stat-card:hover .card-icon {
  transform: scale(1.1) rotate(5deg);
}

.card-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.card-content h3 {
  font-size: 18px;
  color: #303133;
  margin: 0 0 12px 0;
  font-weight: 600;
  transition: color 0.3s ease;
}

.stat-card:hover .card-content h3 {
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.card-number {
  font-size: 36px;
  font-weight: 700;
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 8px;
  flex: 1;
  display: flex;
  align-items: center;
}

.card-list {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.list-item {
  font-size: 14px;
  color: #606266;
  padding: 6px 0;
  border-bottom: 1px dashed #e4e7ed;
  transition: all 0.2s ease;
}

.list-item:last-child {
  border-bottom: none;
}

.list-item.clickable {
  cursor: pointer;
  padding: 6px 8px;
  margin: 0 -8px;
  border-radius: 8px;
  position: relative;
  z-index: 1;
}

.list-item.clickable:hover {
  background: linear-gradient(120deg, rgba(168, 192, 255, 0.1) 0%, rgba(212, 165, 255, 0.1) 100%);
  color: #7c8fe6;
  transform: translateX(5px);
  border-color: transparent;
}

.list-item.clickable:active {
  background: linear-gradient(120deg, rgba(168, 192, 255, 0.2) 0%, rgba(212, 165, 255, 0.2) 100%);
}

.card-desc {
  font-size: 13px;
  color: #909399;
  margin: 0;
  margin-top: auto;
}

/* 时光长河卡片特殊样式 */
.century-range {
  font-size: 20px !important;
  line-height: 1.4;
  font-weight: 600;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .ai-content {
    flex-direction: column;
    text-align: center;
  }

  .ai-text h2 {
    font-size: 22px;
  }

  .ai-text p {
    font-size: 14px;
  }

  .stat-card {
    height: auto;
    min-height: 180px;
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