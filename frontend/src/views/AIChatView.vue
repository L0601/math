<template>
  <div class="ai-chat-view">
    <!-- 顶部导航 -->
    <el-header class="header">
      <div class="header-content">
        <h1>Math-Chronicle 数林史话</h1>
        <el-button type="primary" @click="goToList">返回列表</el-button>
      </div>
    </el-header>

    <div class="chat-container">
      <div class="chat-header">
        <h2>AI 数学史助手</h2>
        <p>向我提问关于数学家和数学史的任何问题</p>
      </div>

      <!-- 快捷问题 -->
      <div class="quick-questions" v-if="messages.length === 0">
        <h3>试试这些问题：</h3>
        <el-button
          v-for="(q, index) in quickQuestions"
          :key="index"
          @click="askQuickQuestion(q)"
          class="quick-btn"
        >
          {{ q }}
        </el-button>
      </div>

      <!-- 对话区域 -->
      <div class="messages-container" ref="messagesContainer">
        <div
          v-for="(msg, index) in messages"
          :key="index"
          :class="['message', msg.role]"
        >
          <!-- 用户消息 -->
          <div v-if="msg.role === 'user'" class="message-content user-message">
            <div class="message-text">{{ msg.content }}</div>
          </div>

          <!-- AI消息 -->
          <div v-else class="message-content ai-message">
            <div class="message-text">{{ msg.content }}</div>

            <!-- 数学家卡片 -->
            <div v-if="msg.mathematicians && msg.mathematicians.length > 0" class="mathematicians-grid">
              <el-card
                v-for="m in msg.mathematicians"
                :key="m.id"
                class="mathematician-card"
                shadow="hover"
                @click="goToDetail(m.id)"
              >
                <div class="card-content">
                  <img v-if="m.image_url" :src="m.image_url" class="avatar" />
                  <div v-else class="avatar-placeholder">{{ (m.name_cn || m.name_en)[0] }}</div>
                  <div class="info">
                    <h4>{{ m.name_cn || m.name_en }}</h4>
                    <p class="years">{{ m.birth_year }} - {{ m.death_year }}</p>
                    <p class="country">{{ m.country_cn }}</p>
                    <p class="research">{{ m.research_areas_cn }}</p>
                  </div>
                </div>
              </el-card>
            </div>

            <!-- 建议问题 -->
            <div v-if="msg.suggestions && msg.suggestions.length > 0" class="suggestions">
              <el-button
                v-for="(s, i) in msg.suggestions"
                :key="i"
                size="small"
                @click="askQuickQuestion(s)"
              >
                {{ s }}
              </el-button>
            </div>
          </div>
        </div>

        <!-- 加载中 -->
        <div v-if="loading" class="message assistant">
          <div class="message-content ai-message loading">
            <el-icon class="is-loading"><Loading /></el-icon>
            <span>思考中...</span>
          </div>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="input-area">
        <el-input
          v-model="inputMessage"
          placeholder="请输入您的问题..."
          @keyup.enter="sendMessage"
          :disabled="loading"
          class="input-box"
        >
          <template #append>
            <el-button
              type="primary"
              @click="sendMessage"
              :disabled="loading || !inputMessage.trim()"
            >
              发送
            </el-button>
          </template>
        </el-input>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { Loading } from '@element-plus/icons-vue'
import { askQuestion } from '../api/ai_chat'
import { ElMessage } from 'element-plus'

const router = useRouter()
const inputMessage = ref('')
const messages = ref([])
const loading = ref(false)
const conversationId = ref(null)
const messagesContainer = ref(null)

const quickQuestions = [
  '谁发明了微积分？',
  '19世纪有哪些著名数学家？',
  '中国有哪些著名数学家？',
  '什么是哥德巴赫猜想？'
]

const askQuickQuestion = (question) => {
  inputMessage.value = question
  sendMessage()
}

const sendMessage = async () => {
  if (!inputMessage.value.trim() || loading.value) return

  const question = inputMessage.value.trim()

  // 添加用户消息
  messages.value.push({
    role: 'user',
    content: question
  })

  inputMessage.value = ''
  loading.value = true

  // 滚动到底部
  await nextTick()
  scrollToBottom()

  try {
    // 调用AI API
    const response = await askQuestion(question, conversationId.value)

    conversationId.value = response.conversation_id

    // 添加AI响应
    messages.value.push({
      role: 'assistant',
      content: response.answer.text,
      mathematicians: response.answer.mathematicians || [],
      suggestions: response.suggestions || []
    })

    // 滚动到底部
    await nextTick()
    scrollToBottom()
  } catch (error) {
    ElMessage.error('AI服务暂时不可用，请稍后再试')
    console.error('发送消息失败:', error)
  } finally {
    loading.value = false
  }
}

const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

const goToDetail = (id) => {
  router.push(`/mathematician/${id}`)
}

const goToList = () => {
  router.push('/list')
}
</script>

<style scoped>
.ai-chat-view {
  min-height: 100vh;
  background: #f5f7fa;
  display: flex;
  flex-direction: column;
}

.header {
  background: white;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  padding: 0 20px;
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
}

.header h1 {
  font-size: 24px;
  margin: 0;
  color: #409eff;
}

.chat-container {
  max-width: 1200px;
  width: 100%;
  margin: 20px auto;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  height: calc(100vh - 140px);
}

.chat-header {
  padding: 20px;
  border-bottom: 1px solid #eee;
  text-align: center;
}

.chat-header h2 {
  margin: 0 0 10px 0;
  color: #303133;
}

.chat-header p {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.quick-questions {
  padding: 20px;
  text-align: center;
}

.quick-questions h3 {
  margin: 0 0 15px 0;
  color: #606266;
  font-size: 16px;
}

.quick-btn {
  margin: 5px;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.message {
  margin-bottom: 20px;
  display: flex;
}

.message.user {
  justify-content: flex-end;
}

.message.assistant {
  justify-content: flex-start;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 8px;
}

.user-message {
  background: #409eff;
  color: white;
}

.ai-message {
  background: #f0f0f0;
  color: #303133;
}

.ai-message.loading {
  display: flex;
  align-items: center;
  gap: 8px;
}

.message-text {
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.mathematicians-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 10px;
  margin-top: 15px;
}

.mathematician-card {
  cursor: pointer;
  transition: transform 0.2s;
}

.mathematician-card:hover {
  transform: translateY(-2px);
}

.card-content {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  object-fit: cover;
}

.avatar-placeholder {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: #409eff;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  font-weight: bold;
}

.info {
  flex: 1;
}

.info h4 {
  margin: 0 0 5px 0;
  font-size: 14px;
  color: #303133;
}

.info p {
  margin: 3px 0;
  font-size: 12px;
  color: #909399;
}

.years {
  font-weight: 500;
  color: #606266;
}

.suggestions {
  margin-top: 10px;
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.input-area {
  padding: 20px;
  border-top: 1px solid #eee;
  background: white;
}

.input-box {
  width: 100%;
}
</style>
