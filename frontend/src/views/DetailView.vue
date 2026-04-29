<template>
  <div class="detail-view">
    <div class="container" v-loading="loading">
      <!-- 返回按钮 -->
      <el-button @click="goBack" class="back-btn">
        <el-icon><ArrowLeft /></el-icon> 返回列表
      </el-button>

      <div v-if="mathematician" class="detail-content">
        <el-row :gutter="40">
          <!-- 左侧内容区 -->
          <el-col :xs="24" :lg="14">
            <!-- 头部信息卡片 -->
            <el-card class="header-card gradient-card">
              <el-row :gutter="30">
                <el-col :span="8">
                  <div class="avatar-wrapper">
                    <el-avatar :size="150" :src="mathematician.image_url" class="main-avatar">
                      <span class="avatar-text" :style="{ fontSize: getAvatarFontSize(mathematician.name_en) }">
                        {{ getFirstWord(mathematician.name_en) }}
                      </span>
                    </el-avatar>
                  </div>
                </el-col>
                <el-col :span="16">
                  <div class="header-info">
                    <h1 class="mathematician-name">{{ mathematician.name_cn || mathematician.name_en }}</h1>
                    <h3 v-if="mathematician.name_cn" class="name-en-fancy">{{ mathematician.name_en }}</h3>

                    <el-descriptions :column="2" border class="info-descriptions">
                      <el-descriptions-item label="⏳ 生卒年份">
                        {{ mathematician.birth_year || '?' }} - {{ mathematician.death_year || '?' }}
                      </el-descriptions-item>
                      <el-descriptions-item label="📅 所属世纪" v-if="mathematician.century">
                        {{ formatCentury(mathematician.century) }}
                      </el-descriptions-item>
                      <el-descriptions-item label="🎂 出生日期" v-if="mathematician.birth_date">
                        {{ mathematician.birth_date }}
                      </el-descriptions-item>
                      <el-descriptions-item label="📍 出生地" v-if="mathematician.birth_place_en">
                        {{ mathematician.birth_place_en }}
                      </el-descriptions-item>
                      <el-descriptions-item label="🌍 国家" v-if="mathematician.country_cn || mathematician.country_en">
                        {{ mathematician.country_cn || mathematician.country_en }}
                      </el-descriptions-item>
                      <el-descriptions-item label="👤 性别" v-if="mathematician.gender">
                        {{ mathematician.gender === 'male' ? '男' : mathematician.gender === 'female' ? '女' : '未知' }}
                      </el-descriptions-item>
                    </el-descriptions>
                  </div>
                </el-col>
              </el-row>
            </el-card>

            <!-- 简介 -->
            <el-card class="section-card summary-card animate-fade-in" v-if="mathematician.summary_en">
              <template #header>
                <div class="section-header">
                  <span class="section-icon">📝</span>
                  <h2>简介 Summary</h2>
                </div>
              </template>
              <p class="summary-text">{{ mathematician.summary_en }}</p>
            </el-card>

            <!-- 研究领域 -->
            <el-card class="section-card research-card animate-fade-in" v-if="mathematician.research_areas_cn || mathematician.research_areas_en">
              <template #header>
                <div class="section-header">
                  <span class="section-icon">🔬</span>
                  <h2>研究领域 Research Areas</h2>
                </div>
              </template>
              <div class="tags">
                <el-tag
                  v-for="(area, index) in researchAreas"
                  :key="index"
                  type="primary"
                  size="large"
                  effect="dark"
                  class="fancy-tag"
                >
                  {{ area }}
                </el-tag>
              </div>
            </el-card>

            <!-- 教育背景 -->
            <el-card class="section-card education-card animate-fade-in" v-if="mathematician.university_cn || mathematician.university_en">
              <template #header>
                <div class="section-header">
                  <span class="section-icon">🎓</span>
                  <h2>教育背景 Education</h2>
                </div>
              </template>
              <div class="tags">
                <el-tag
                  v-for="(uni, index) in universities"
                  :key="index"
                  type="success"
                  size="large"
                  effect="dark"
                  class="fancy-tag"
                >
                  {{ uni }}
                </el-tag>
              </div>
            </el-card>

            <!-- 死亡信息 -->
            <el-card class="section-card info-card animate-fade-in" v-if="mathematician.death_date || mathematician.death_place_en">
              <template #header>
                <div class="section-header">
                  <span class="section-icon">ℹ️</span>
                  <h2>其他信息</h2>
                </div>
              </template>
              <el-descriptions :column="1" border>
                <el-descriptions-item label="📅 死亡日期" v-if="mathematician.death_date">
                  {{ mathematician.death_date }}
                </el-descriptions-item>
                <el-descriptions-item label="📍 死亡地" v-if="mathematician.death_place_en">
                  {{ mathematician.death_place_en }}
                </el-descriptions-item>
              </el-descriptions>
            </el-card>

            <!-- 原始链接 -->
            <el-card class="section-card reference-card animate-fade-in" v-if="mathematician.detail_url">
              <template #header>
                <div class="section-header">
                  <span class="section-icon">🔗</span>
                  <h2>参考资料</h2>
                </div>
              </template>
              <el-link :href="mathematician.detail_url" target="_blank" type="primary" class="reference-link">
                <span>🌐 查看原始资料（MacTutor History of Mathematics）</span>
              </el-link>
            </el-card>
          </el-col>

          <!-- 右侧 AI 问答区 -->
          <el-col :xs="24" :lg="10">
            <el-card class="ai-card sticky-card">
              <template #header>
                <div class="ai-header">
                  <h2>🤖 AI 问答</h2>
                  <el-tag type="info" size="small">点击提问</el-tag>
                </div>
              </template>

              <div class="preset-questions">
                <el-button
                  v-for="(question, index) in presetQuestions"
                  :key="index"
                  :type="selectedQuestion === index ? 'primary' : 'default'"
                  :loading="aiLoading && selectedQuestion === index"
                  :disabled="aiLoading"
                  @click="askQuestion(question, index)"
                  class="question-btn"
                  size="small"
                >
                  {{ question }}
                </el-button>
              </div>

              <!-- 自定义问题输入 -->
              <div class="custom-question">
                <div class="custom-question-header">✍️ 自定义问题</div>
                <el-input
                  v-model="customQuestion"
                  type="textarea"
                  :rows="3"
                  placeholder="输入你想问的问题..."
                  :disabled="aiLoading"
                  @keyup.ctrl.enter="askCustomQuestion"
                />
                <el-button
                  type="primary"
                  :loading="aiLoading && selectedQuestion === -1"
                  :disabled="!customQuestion.trim() || aiLoading"
                  @click="askCustomQuestion"
                  style="margin-top: 10px; width: 100%;"
                >
                  <el-icon v-if="!aiLoading"><ChatDotRound /></el-icon>
                  {{ aiLoading && selectedQuestion === -1 ? '正在思考...' : '提问' }}
                </el-button>
              </div>

              <div v-if="aiAnswer" class="ai-answer">
                <div class="ai-answer-header">💡 AI 回答</div>
                <div class="answer-content">{{ aiAnswer }}</div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <el-empty v-else description="数据加载失败" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { getMathematicianDetail } from '../api/mathematician'
import { askQuestionDirect } from '../api/ai_chat'
import { ArrowLeft, ChatDotRound } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()

const mathematician = ref(null)
const loading = ref(false)

// AI 问答相关
const aiLoading = ref(false)
const aiAnswer = ref('')
const selectedQuestion = ref(null)
const customQuestion = ref('')

// 预设问题
const presetQuestions = [
  '如何评价这位数学家？',
  '这位数学家最伟大的成就是什么？',
  '这位数学家对后世有什么影响？',
  '这位数学家的主要研究领域和贡献是什么？',
  '关于这位数学家有哪些有趣的故事？'
]

// 格式化世纪显示
const formatCentury = (century) => {
  if (!century) return ''
  if (century < 0) {
    return `公元前${Math.abs(century)}世纪`
  }
  return `${century}世纪`
}

// 解析研究领域（分号或逗号分隔）
const researchAreas = computed(() => {
  if (!mathematician.value) return []
  const areas = mathematician.value.research_areas_cn || mathematician.value.research_areas_en || ''
  return areas.split(/[;,，；]/).map(s => s.trim()).filter(s => s)
})

// 解析大学
const universities = computed(() => {
  if (!mathematician.value) return []
  const unis = mathematician.value.university_cn || mathematician.value.university_en || ''
  return unis.split(/[;,，；]/).map(s => s.trim()).filter(s => s)
})

// 获取名字的第一个单词
const getFirstWord = (name) => {
  if (!name) return '?'
  // 移除逗号后的内容，如 "Abel, Niels Henrik" -> "Abel"
  const withoutComma = name.split(',')[0].trim()
  // 取第一个单词
  const firstWord = withoutComma.split(' ')[0]
  return firstWord
}

// 根据名字长度计算头像字体大小（详情页头像更大，需要更大的字体）
const getAvatarFontSize = (name) => {
  const firstWord = getFirstWord(name)
  const length = firstWord.length

  // 150px头像，根据字符数动态计算字体大小，确保完整显示
  // 基本原则：头像宽度约140px可用（减去padding），按比例放大
  if (length <= 3) {
    return '52px'
  } else if (length <= 4) {
    return '45px'
  } else if (length <= 5) {
    return '38px'
  } else if (length <= 6) {
    return '34px'
  } else if (length <= 7) {
    return '30px'
  } else if (length <= 8) {
    return '26px'
  } else if (length <= 9) {
    return '24px'
  } else if (length <= 10) {
    return '22px'
  } else if (length <= 11) {
    return '20px'
  } else if (length <= 12) {
    return '19px'
  } else {
    return '17px'  // 超长名字最小字体
  }
}

// 返回
const goBack = () => {
  router.back()
}

// 加载数据
const loadData = async () => {
  loading.value = true
  try {
    const id = route.params.id
    const response = await getMathematicianDetail(id)
    mathematician.value = response.data
  } catch (error) {
    console.error('加载详情失败:', error)
  } finally {
    loading.value = false
  }
}

// 询问AI问题
const askQuestion = async (question, index) => {
  if (!mathematician.value) return

  selectedQuestion.value = index
  aiLoading.value = true
  aiAnswer.value = ''

  try {
    const mathematicianName = mathematician.value.name_cn || mathematician.value.name_en
    const fullQuestion = `关于数学家${mathematicianName}：${question}`

    // 使用直接问AI的接口，不查询数据库
    const response = await askQuestionDirect(fullQuestion)
    aiAnswer.value = response.answer.text
  } catch (error) {
    console.error('AI 回答失败:', error)
    ElMessage.error('获取 AI 回答失败，请稍后重试')
  } finally {
    aiLoading.value = false
  }
}

// 询问自定义问题
const askCustomQuestion = async () => {
  if (!mathematician.value || !customQuestion.value.trim()) return

  selectedQuestion.value = -1
  aiLoading.value = true
  aiAnswer.value = ''

  try {
    const mathematicianName = mathematician.value.name_cn || mathematician.value.name_en
    const fullQuestion = `关于数学家${mathematicianName}：${customQuestion.value.trim()}`

    // 使用直接问AI的接口，不查询数据库
    const response = await askQuestionDirect(fullQuestion)
    aiAnswer.value = response.answer.text

    // 清空输入框
    customQuestion.value = ''
  } catch (error) {
    console.error('AI 回答失败:', error)
    ElMessage.error('获取 AI 回答失败，请稍后重试')
  } finally {
    aiLoading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.detail-view {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e8eef5 100%);
  padding: 30px 20px;
}

.container {
  max-width: 1000px;
  margin: 0 auto;
}

.back-btn {
  margin-bottom: 20px;
  transition: all 0.3s ease;
}

.back-btn:hover {
  transform: translateX(-5px);
}

/* 动画效果 */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-in {
  animation: fadeIn 0.6s ease-out;
}

/* 头部卡片美化 */
.header-card {
  margin-bottom: 20px;
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 50%, #fbc2eb 100%);
  border: none;
  box-shadow: 0 8px 24px rgba(168, 192, 255, 0.3);
  overflow: hidden;
  position: relative;
}

.header-card::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
  pointer-events: none;
  z-index: 0;
}

.header-card :deep(.el-card__body) {
  position: relative;
  z-index: 1;
}

.avatar-wrapper {
  text-align: center;
  position: relative;
  z-index: 10;
  padding: 15px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.main-avatar {
  border: 5px solid rgba(255, 255, 255, 0.5);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15),
              0 0 40px rgba(255, 255, 255, 0.4);
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%) !important;
  font-weight: bold;
  color: white;
  transition: transform 0.3s ease;
  position: relative;
  z-index: 10;
}

.main-avatar:hover {
  transform: scale(1.05);
}

.header-info {
  color: white;
}

.mathematician-name {
  font-size: 36px;
  margin: 0 0 10px 0;
  color: white;
  font-weight: 700;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
}

.name-en-fancy {
  font-size: 20px;
  color: rgba(255, 255, 255, 0.9);
  margin: 0 0 20px 0;
  font-style: italic;
  text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.2);
}

.info-descriptions {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 8px;
  overflow: hidden;
}

.info-descriptions :deep(.el-descriptions__label) {
  font-weight: 600;
}

.header-card :deep(.el-avatar) {
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%);
  font-weight: bold;
  color: white;
}

.avatar-text {
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  user-select: none;
  padding: 0 10px;
  line-height: 1;
  white-space: nowrap;
  width: 100%;
  height: 100%;
}

/* Section卡片通用样式 */
.section-card {
  margin-bottom: 20px;
  border: none;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.section-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
}

.section-header {
  display: flex;
  align-items: center;
  gap: 10px;
}

.section-icon {
  font-size: 24px;
  display: inline-block;
  animation: bounce 2s ease-in-out infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-5px);
  }
}

.section-card h2 {
  margin: 0;
  font-size: 20px;
  color: #303133;
  font-weight: 600;
}

/* 简介卡片 */
.summary-card {
  background: linear-gradient(135deg, #fff8e1 0%, #ffffff 100%);
}

.summary-text {
  font-size: 15px;
  line-height: 1.8;
  color: #606266;
  text-align: justify;
}

/* 研究领域卡片 */
.research-card {
  background: linear-gradient(135deg, #e3f2fd 0%, #ffffff 100%);
}

/* 教育背景卡片 */
.education-card {
  background: linear-gradient(135deg, #f1f8e9 0%, #ffffff 100%);
}

/* 其他信息卡片 */
.info-card {
  background: linear-gradient(135deg, #fce4ec 0%, #ffffff 100%);
}

/* 参考资料卡片 */
.reference-card {
  background: linear-gradient(135deg, #e0f2f1 0%, #ffffff 100%);
}

.reference-link {
  font-size: 16px;
  font-weight: 500;
}

.reference-link:hover {
  transform: translateX(5px);
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.fancy-tag {
  font-size: 14px;
  padding: 8px 16px;
  border-radius: 20px;
  font-weight: 500;
  transition: all 0.3s ease;
  cursor: default;
}

.fancy-tag:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* AI 问答模块样式 */
.ai-card {
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 50%, #fbc2eb 100%);
  border: none;
  box-shadow: 0 8px 24px rgba(168, 192, 255, 0.4);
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
  background:
    linear-gradient(45deg, transparent 30%, rgba(255,255,255,0.1) 50%, transparent 70%);
  background-size: 200% 200%;
  animation: shimmer 3s ease-in-out infinite;
  pointer-events: none;
}

@keyframes shimmer {
  0%, 100% {
    background-position: 0% 0%;
  }
  50% {
    background-position: 100% 100%;
  }
}

.ai-card :deep(.el-card__header) {
  padding: 18px 20px;
  background: rgba(255, 255, 255, 0.1);
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
}

.ai-card :deep(.el-card__body) {
  padding: 20px;
  position: relative;
  z-index: 1;
}

.sticky-card {
  position: sticky;
  top: 20px;
  max-height: calc(100vh - 100px);
  overflow-y: auto;
}

.sticky-card::-webkit-scrollbar {
  width: 6px;
}

.sticky-card::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
}

.sticky-card::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 3px;
}

.sticky-card::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.5);
}

.ai-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
}

.ai-header h2 {
  font-size: 18px !important;
  margin: 0;
  color: white;
  font-weight: 600;
}

.preset-questions {
  display: flex;
  flex-direction: column;
  gap: 12px;
  align-items: stretch;
}

.question-btn {
  display: flex !important;
  text-align: left !important;
  height: auto;
  padding: 14px 18px !important;
  white-space: normal;
  word-wrap: break-word;
  line-height: 1.6;
  font-size: 14px;
  width: 100% !important;
  justify-content: flex-start !important;
  align-items: flex-start !important;
  margin: 0 !important;
  background: rgba(255, 255, 255, 0.95) !important;
  border: 2px solid rgba(255, 255, 255, 0.3) !important;
  color: #303133 !important;
  transition: all 0.3s ease !important;
  position: relative;
  overflow: hidden;
}

.question-btn::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  border-radius: 50%;
  background: rgba(102, 126, 234, 0.2);
  transform: translate(-50%, -50%);
  transition: width 0.6s, height 0.6s;
}

.question-btn:hover::before {
  width: 300px;
  height: 300px;
}

.question-btn:hover {
  transform: translateX(5px);
  border-color: white !important;
  box-shadow: 0 4px 12px rgba(255, 255, 255, 0.3);
}

.question-btn.el-button--primary {
  background: linear-gradient(120deg, #a8c0ff 0%, #d4a5ff 100%) !important;
  color: white !important;
  border: 2px solid rgba(255, 255, 255, 0.5) !important;
  font-weight: 600;
}

.question-btn :deep(span) {
  display: block;
  text-align: left;
  width: 100%;
  flex: 1;
  position: relative;
  z-index: 1;
}

.custom-question {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 2px solid rgba(255, 255, 255, 0.2);
}

.custom-question-header {
  color: white;
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.custom-question :deep(.el-textarea__inner) {
  font-size: 14px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  background: rgba(255, 255, 255, 0.95);
  transition: all 0.3s ease;
}

.custom-question :deep(.el-textarea__inner):focus {
  border-color: white;
  box-shadow: 0 0 12px rgba(255, 255, 255, 0.3);
}

.custom-question :deep(.el-button) {
  background: rgba(255, 255, 255, 0.95);
  border: 2px solid rgba(255, 255, 255, 0.3);
  color: #667eea;
  font-weight: 600;
  transition: all 0.3s ease;
}

.custom-question :deep(.el-button):hover {
  background: white;
  border-color: white;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255, 255, 255, 0.3);
}

.ai-answer {
  margin-top: 20px;
}

.ai-answer-header {
  color: white;
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.answer-content {
  background: rgba(255, 255, 255, 0.98);
  padding: 20px;
  border-radius: 12px;
  line-height: 1.8;
  color: #303133;
  white-space: pre-wrap;
  word-wrap: break-word;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1),
              0 0 20px rgba(255, 255, 255, 0.2);
  font-size: 14px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  animation: fadeIn 0.5s ease-out;
}

/* 响应式布局：小屏幕上AI卡片不固定 */
@media (max-width: 1200px) {
  .sticky-card {
    position: static;
    max-height: none;
    margin-top: 20px;
  }
}
</style>
