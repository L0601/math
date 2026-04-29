<template>
  <div class="list-view">
    <!-- 顶部导航 -->
    <el-header class="header">
      <div class="header-content">
        <h1>Math-Chronicle 数林史话</h1>
      </div>
    </el-header>

    <!-- 数据统计概览 -->
    <div class="stats-overview">
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon">📚</div>
          <div class="stat-text">
            <div class="stat-number">{{ pagination.total }}</div>
            <div class="stat-label">数学家总数</div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 搜索栏 -->
    <div class="search-bar">
      <div class="search-wrapper">
        <el-input
          v-model="searchKeyword"
          placeholder="🔍 搜索数学家（支持中英文姓名、国家、领域...）"
          clearable
          @input="handleSearch"
          size="large"
          class="search-input"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
      </div>
    </div>

    <!-- 筛选器 -->
    <div class="filters-container">
      <el-card class="filters-card">
        <div class="filters">
          <div class="filter-item">
            <span class="filter-label">📅 世纪</span>
            <el-select v-model="filters.century" placeholder="选择世纪" clearable @change="loadData">
              <el-option v-for="c in centuries" :key="c" :label="formatCentury(c)" :value="c" />
            </el-select>
          </div>
          <div class="filter-item">
            <span class="filter-label">🌍 国家</span>
            <el-autocomplete
              v-model="filters.country"
              placeholder="选择或输入国家"
              clearable
              @select="handleCountrySelect"
              @clear="handleFilterClear"
              :fetch-suggestions="querySearchCountry"
              :trigger-on-focus="true"
            />
          </div>
          <div class="filter-item">
            <span class="filter-label">🔬 研究领域</span>
            <el-autocomplete
              v-model="filters.research_area"
              placeholder="选择或输入领域"
              clearable
              @select="handleResearchAreaSelect"
              @clear="handleFilterClear"
              :fetch-suggestions="querySearchResearchArea"
              :trigger-on-focus="true"
            />
          </div>
        </div>
      </el-card>
    </div>

    <!-- 数学家卡片列表 -->
    <div class="mathematician-list" v-loading="loading">
      <el-empty v-if="mathematicians.length === 0" description="暂无数据" />
      <el-row :gutter="20" v-else>
        <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="math in mathematicians" :key="math.id">
          <el-card class="math-card" shadow="hover" @click="goToDetail(math.id)">
            <div class="card-header">
              <el-avatar :size="80" :src="math.image_url">
                <span class="avatar-text" :style="{ fontSize: getAvatarFontSize(math.name_en) }">
                  {{ getFirstWord(math.name_en) }}
                </span>
              </el-avatar>
            </div>
            <div class="card-body">
              <h3>{{ math.name_cn || math.name_en }}</h3>
              <p class="name-en" v-if="math.name_cn">{{ math.name_en }}</p>
              <p class="years">
                {{ math.birth_year || '?' }} - {{ math.death_year || '?' }}
                <span v-if="math.century">({{ formatCentury(math.century) }})</span>
              </p>
              <el-tag v-if="math.country_cn" size="small">{{ math.country_cn }}</el-tag>
              <p class="research-areas" v-if="math.research_areas_cn">
                {{ math.research_areas_cn }}
              </p>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 分页 -->
    <div class="pagination">
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.limit"
        :page-sizes="[12, 24, 36, 48]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadData"
        @current-change="loadData"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getMathematiciansList, getCountries, getResearchAreas } from '../api/mathematician'
import { Search } from '@element-plus/icons-vue'

const router = useRouter()
const activeMenu = ref('/')

// 数据
const mathematicians = ref([])
const loading = ref(false)
const searchKeyword = ref('')

// 分页
const pagination = reactive({
  page: 1,
  limit: 12,
  total: 0
})

// 筛选条件
const filters = reactive({
  century: null,
  country: '',
  research_area: ''
})

// 世纪选项
const centuries = ref([])
for (let i = -5; i <= 21; i++) {
  centuries.value.push(i)
}

// 国家和研究领域列表（用于自动完成）
const countries = ref([])
const researchAreas = ref([])

// 加载数据
const loadData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      limit: pagination.limit,
      ...filters,
      search: searchKeyword.value
    }
    // 移除空值
    Object.keys(params).forEach(key => {
      if (params[key] === '' || params[key] === null) {
        delete params[key]
      }
    })

    const response = await getMathematiciansList(params)
    mathematicians.value = response.data.data
    pagination.total = response.data.total
  } catch (error) {
    console.error('加载数据失败:', error)
  } finally {
    loading.value = false
  }
}

// 搜索
let searchTimer = null
const handleSearch = () => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    pagination.page = 1
    loadData()
  }, 500)
}

// 加载国家列表
const loadCountries = async () => {
  try {
    const response = await getCountries()
    countries.value = response.data.data || []
  } catch (error) {
    console.error('加载国家列表失败:', error)
  }
}

// 加载研究领域列表
const loadResearchAreas = async () => {
  try {
    const response = await getResearchAreas()
    researchAreas.value = response.data.data || []
  } catch (error) {
    console.error('加载研究领域列表失败:', error)
  }
}

// 国家自动完成查询方法（本地过滤，无输入时返回前5个）
const querySearchCountry = (queryString, callback) => {
  if (!queryString) {
    // 无输入时，返回前5个国家作为提示
    const results = countries.value.slice(0, 5).map(item => ({ value: item }))
    callback(results)
  } else {
    // 有输入时，过滤匹配的国家
    const results = countries.value
      .filter(item => item.toLowerCase().includes(queryString.toLowerCase()))
      .map(item => ({ value: item }))
    callback(results)
  }
}

// 研究领域自动完成查询方法（本地过滤，无输入时返回前5个）
const querySearchResearchArea = (queryString, callback) => {
  if (!queryString) {
    // 无输入时，返回前5个研究领域作为提示
    const results = researchAreas.value.slice(0, 5).map(item => ({ value: item }))
    callback(results)
  } else {
    // 有输入时，过滤匹配的研究领域
    const results = researchAreas.value
      .filter(item => item.toLowerCase().includes(queryString.toLowerCase()))
      .map(item => ({ value: item }))
    callback(results)
  }
}

// 处理国家选择
const handleCountrySelect = (item) => {
  filters.country = item.value
  pagination.page = 1
  loadData()
}

// 处理研究领域选择
const handleResearchAreaSelect = (item) => {
  filters.research_area = item.value
  pagination.page = 1
  loadData()
}

// 处理清空
const handleFilterClear = () => {
  pagination.page = 1
  loadData()
}

// 跳转详情页
const goToDetail = (id) => {
  router.push(`/mathematician/${id}`)
}

// 格式化世纪显示
const formatCentury = (century) => {
  if (!century) return ''
  if (century < 0) {
    return `公元前${Math.abs(century)}世纪`
  }
  return `${century}世纪`
}

// 获取名字的第一个单词
const getFirstWord = (name) => {
  if (!name) return '?'
  // 移除逗号后的内容，如 "Abel, Niels Henrik" -> "Abel"
  const withoutComma = name.split(',')[0].trim()
  // 取第一个单词
  const firstWord = withoutComma.split(' ')[0]
  return firstWord
}

// 根据名字长度计算头像字体大小
const getAvatarFontSize = (name) => {
  const firstWord = getFirstWord(name)
  const length = firstWord.length

  // 80px头像，根据字符数动态计算字体大小，确保完整显示
  // 基本原则：头像宽度约70px可用（减去padding），每个字符平均占用的宽度 = 70 / 字符数
  if (length <= 3) {
    return '28px'
  } else if (length <= 4) {
    return '24px'
  } else if (length <= 5) {
    return '20px'
  } else if (length <= 6) {
    return '18px'
  } else if (length <= 7) {
    return '16px'
  } else if (length <= 8) {
    return '14px'
  } else if (length <= 9) {
    return '13px'
  } else if (length <= 10) {
    return '12px'
  } else if (length <= 11) {
    return '11px'
  } else if (length <= 12) {
    return '10px'
  } else {
    return '9px'  // 超长名字最小字体
  }
}

// 初始化
onMounted(() => {
  loadData()
  loadCountries()
  loadResearchAreas()
})
</script>

<style scoped>
/* 整体布局 - 柔和三色渐变背景 */
.list-view {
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

/* 数据统计概览 */
.stats-overview {
  max-width: 1400px;
  margin: 30px auto 20px;
  padding: 0 20px;
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
  justify-content: center;
}

.stat-card {
  flex: 1;
  min-width: 200px;
  max-width: 300px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 255, 255, 0.95) 100%);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(168, 192, 255, 0.3);
  border-radius: 16px;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(168, 192, 255, 0.3);
  border-color: rgba(168, 192, 255, 0.5);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 10px;
}

.stat-icon {
  font-size: 40px;
  animation: bounce 2s infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-5px);
  }
}

.stat-text {
  flex: 1;
}

.stat-number {
  font-size: 32px;
  font-weight: bold;
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  line-height: 1.2;
}

.stat-label {
  font-size: 14px;
  color: #606266;
  margin-top: 5px;
}

/* 搜索栏 */
.search-bar {
  max-width: 900px;
  margin: 0 auto 25px;
  padding: 0 20px;
}

.search-wrapper {
  position: relative;
}

.search-input :deep(.el-input__wrapper) {
  border-radius: 30px;
  padding: 12px 25px;
  box-shadow: 0 8px 25px rgba(168, 192, 255, 0.3);
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border: 2px solid transparent;
  transition: all 0.3s ease;
}

.search-input :deep(.el-input__wrapper):hover {
  box-shadow: 0 12px 35px rgba(168, 192, 255, 0.4);
  border-color: rgba(168, 192, 255, 0.3);
}

.search-input :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 12px 40px rgba(168, 192, 255, 0.5);
  border-color: rgba(168, 192, 255, 0.6);
  background: white;
}

.search-input :deep(.el-input__inner) {
  font-size: 16px;
}

/* 筛选器容器 */
.filters-container {
  max-width: 1400px;
  margin: 0 auto 30px;
  padding: 0 20px;
}

.filters-card {
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 255, 255, 0.95) 100%);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(168, 192, 255, 0.3);
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.filters-card:hover {
  box-shadow: 0 8px 30px rgba(168, 192, 255, 0.2);
}

.filters {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
  align-items: center;
  padding: 10px 0;
}

.filter-item {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
  min-width: 200px;
}

.filter-label {
  font-size: 15px;
  font-weight: 600;
  color: #606266;
  white-space: nowrap;
}

.filter-item :deep(.el-select),
.filter-item :deep(.el-autocomplete) {
  flex: 1;
}

.filter-item :deep(.el-input__wrapper) {
  border-radius: 20px;
  box-shadow: 0 2px 8px rgba(168, 192, 255, 0.15);
  background: white;
  border: 1px solid rgba(168, 192, 255, 0.2);
  transition: all 0.3s ease;
}

.filter-item :deep(.el-input__wrapper):hover {
  box-shadow: 0 4px 12px rgba(168, 192, 255, 0.25);
  border-color: rgba(168, 192, 255, 0.4);
}

.filter-item :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 4px 15px rgba(168, 192, 255, 0.35);
  border-color: rgba(168, 192, 255, 0.6);
}

/* 数学家卡片列表 */
.mathematician-list {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px 40px;
  min-height: 400px;
}

.mathematician-list :deep(.el-row) {
  animation: listFadeIn 0.6s ease-in;
}

@keyframes listFadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.math-card {
  cursor: pointer;
  margin-bottom: 20px;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  border-radius: 20px;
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
  transform: translateY(-12px) scale(1.02);
  box-shadow: 0 20px 40px rgba(168, 192, 255, 0.3);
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
  margin-bottom: 15px;
  padding: 25px 20px 15px;
  background: linear-gradient(135deg, rgba(168, 192, 255, 0.15) 0%, rgba(212, 165, 255, 0.15) 50%, rgba(251, 194, 235, 0.15) 100%);
  position: relative;
}

.card-header::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 100px;
  height: 100px;
  background: radial-gradient(circle, rgba(168, 192, 255, 0.3) 0%, transparent 70%);
  border-radius: 50%;
  filter: blur(20px);
}

.card-header :deep(.el-avatar) {
  border: 3px solid white;
  box-shadow: 0 8px 20px rgba(168, 192, 255, 0.3);
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  font-weight: bold;
  color: white;
  position: relative;
  z-index: 1;
  transition: all 0.3s ease;
}

.math-card:hover .card-header :deep(.el-avatar) {
  transform: scale(1.1);
  box-shadow: 0 12px 30px rgba(168, 192, 255, 0.5);
}

.avatar-text {
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  user-select: none;
  padding: 0 5px;
  line-height: 1;
  white-space: nowrap;
  width: 100%;
  height: 100%;
}

.card-body {
  padding: 0 20px 20px;
}

.card-body h3 {
  margin: 10px 0 5px;
  font-size: 18px;
  color: #303133;
  font-weight: 600;
  transition: color 0.3s ease;
}

.math-card:hover .card-body h3 {
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.name-en {
  font-size: 13px;
  color: #909399;
  margin: 5px 0;
  font-style: italic;
}

.years {
  font-size: 14px;
  color: #606266;
  margin: 8px 0;
  font-weight: 500;
}

.years span {
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-weight: 600;
}

.card-body :deep(.el-tag) {
  border-radius: 12px;
  padding: 4px 12px;
  background: linear-gradient(135deg, rgba(168, 192, 255, 0.15) 0%, rgba(212, 165, 255, 0.15) 100%);
  border: 1px solid rgba(168, 192, 255, 0.4);
  color: #7c8fe6;
  font-weight: 500;
  transition: all 0.3s ease;
}

.math-card:hover .card-body :deep(.el-tag) {
  transform: scale(1.05);
  box-shadow: 0 2px 8px rgba(168, 192, 255, 0.3);
}

.research-areas {
  font-size: 13px;
  color: #909399;
  margin-top: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-height: 1.6;
}

/* 分页器 */
.pagination {
  max-width: 1400px;
  margin: 30px auto 40px;
  padding: 0 20px;
  display: flex;
  justify-content: center;
}

.pagination :deep(.el-pagination) {
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(255, 255, 255, 0.95) 100%);
  backdrop-filter: blur(10px);
  padding: 20px;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(168, 192, 255, 0.2);
  border: 1px solid rgba(168, 192, 255, 0.2);
}

.pagination :deep(.el-pager li) {
  transition: all 0.3s ease;
}

.pagination :deep(.el-pager li:hover) {
  background: linear-gradient(120deg, rgba(168, 192, 255, 0.2) 0%, rgba(212, 165, 255, 0.2) 100%);
}

.pagination :deep(.el-pager li.is-active) {
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  color: white;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .stats-overview {
    flex-direction: column;
  }

  .stat-card {
    max-width: 100%;
  }

  .filters {
    flex-direction: column;
  }

  .filter-item {
    width: 100%;
  }
}
</style>
