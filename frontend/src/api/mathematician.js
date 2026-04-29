/**
 * 数学家API调用模块
 */
import axios from 'axios'

// API基础URL - 生产环境为空字符串（使用相对路径），开发环境指向 localhost:5002
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:5002'

// 创建axios实例
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

/**
 * 获取数学家列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export const getMathematiciansList = (params) => {
  return apiClient.get('/api/mathematicians/list', { params })
}

/**
 * 获取数学家详情
 * @param {number} id - 数学家ID
 * @returns {Promise}
 */
export const getMathematicianDetail = (id) => {
  return apiClient.get(`/api/mathematicians/${id}`)
}

/**
 * 快速搜索
 * @param {string} keyword - 搜索关键词
 * @returns {Promise}
 */
export const quickSearch = (keyword) => {
  return apiClient.get('/api/mathematicians/search/quick', {
    params: { q: keyword }
  })
}

/**
 * 获取统计数据
 * @returns {Promise}
 */
export const getStats = () => {
  return apiClient.get('/api/mathematicians/stats/overview')
}

/**
 * 获取所有国家列表
 * @returns {Promise}
 */
export const getCountries = () => {
  return apiClient.get('/api/mathematicians/countries')
}

/**
 * 获取所有研究领域列表
 * @returns {Promise}
 */
export const getResearchAreas = () => {
  return apiClient.get('/api/mathematicians/research-areas')
}

export default {
  getMathematiciansList,
  getMathematicianDetail,
  quickSearch,
  getStats,
  getCountries,
  getResearchAreas
}
