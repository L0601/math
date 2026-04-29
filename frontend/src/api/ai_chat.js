/**
 * AI问答API
 */
import axios from 'axios'

// API基础URL - 生产环境为空字符串（使用相对路径），开发环境指向 localhost:5002
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:5002'

/**
 * 发送问题给AI
 * @param {string} question - 用户问题
 * @param {string} conversationId - 对话ID（可选）
 * @param {Array} history - 历史对话（可选）
 * @returns {Promise}
 */
export const askQuestion = async (question, conversationId = null, history = []) => {
  try {
    const response = await axios.post(`${API_BASE_URL}/api/ai-chat/ask`, {
      question,
      conversation_id: conversationId,
      history
    })
    return response.data
  } catch (error) {
    console.error('AI问答请求失败:', error)
    throw error
  }
}

/**
 * 直接问AI（不查询数据库）
 * 用于个人页面等场景
 * @param {string} question - 用户问题
 * @param {string} conversationId - 对话ID（可选）
 * @returns {Promise}
 */
export const askQuestionDirect = async (question, conversationId = null) => {
  try {
    const response = await axios.post(`${API_BASE_URL}/api/ai-chat/ask-direct`, {
      question,
      conversation_id: conversationId
    })
    return response.data
  } catch (error) {
    console.error('AI问答请求失败:', error)
    throw error
  }
}

/**
 * 健康检查
 */
export const checkHealth = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/ai-chat/health`)
    return response.data
  } catch (error) {
    console.error('健康检查失败:', error)
    throw error
  }
}
