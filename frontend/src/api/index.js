/**
 * API 接口封装层
 * 统一管理所有后端接口请求
 * 开发环境通过 Vite 代理转发，无需处理跨域
 */
import axios from 'axios'

// 创建 axios 实例，baseURL 为空（通过 Vite proxy 转发）
const api = axios.create({
  baseURL: '/api',
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' }
})

// 请求拦截器：自动携带登录 token
api.interceptors.request.use(
  config => {
    const token = sessionStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => Promise.reject(error)
)

// 响应拦截器：统一错误处理
api.interceptors.response.use(
  response => response.data,
  error => {
    console.error('[API 错误]', error.response?.data || error.message)
    return Promise.reject(error)
  }
)

// ==================== 认证接口 ====================

/** 用户登录 */
export function login(username, password) {
  return api.post('/auth/login', { username, password })
}

/** 用户登出 */
export function logout() {
  return api.post('/auth/logout')
}

/** 查询登录状态 */
export function getLoginStatus() {
  return api.get('/auth/status')
}

// ==================== 统计接口 ====================

/** 数据总览 */
export function getSummary() {
  return api.get('/stats/summary')
}

/** 市区分布 */
export function getDistrict() {
  return api.get('/stats/district')
}

/** 电梯分布 */
export function getElevator() {
  return api.get('/stats/elevator')
}

/** 价格区间 */
export function getPriceRange() {
  return api.get('/stats/price_range')
}

/** 面积区间 */
export function getAreaRange() {
  return api.get('/stats/area_range')
}

/** 装修分布 */
export function getDecoration() {
  return api.get('/stats/decoration')
}

/** 年份分布 */
export function getYear() {
  return api.get('/stats/year')
}

/** 户型分布 */
export function getRoomType() {
  return api.get('/stats/room_type')
}

/** 朝向分布 */
export function getOrientation() {
  return api.get('/stats/orientation')
}

/** 楼层分布 */
export function getFloor() {
  return api.get('/stats/floor')
}

// ==================== 数据查询接口 ====================

/** 房源列表（分页+筛选） */
export function getDataList(params = {}) {
  return api.get('/data/list', { params })
}

/** 筛选下拉选项 */
export function getFilters() {
  return api.get('/data/filters')
}

// ==================== 图表导出接口 ====================

/**
 * 批量导出图表图片（将多个图表一次性发送到后端保存）
 * 参数：
 *   charts: [{ imageData: "base64数据", fileName: "图表名称" }, ...]
 * 返回：
 *   { code: 200, message: "...", data: { savedFiles: [...], totalCount: N } }
 */
export function exportCharts(charts) {
  return api.post('/export/charts', { charts })
}

/**
 * 导出单个图表图片
 * 参数：
 *   imageData: "data:image/png;base64,..."
 *   fileName:  图表名称（可选）
 */
export function exportChart(imageData, fileName) {
  return api.post('/export/chart', { imageData, fileName })
}

// ==================== AI 对话记录接口 ====================

/** 获取用户的对话会话列表 */
export function getConversations(userId) {
  return api.get('/conv/conversations', { params: { userId } })
}

/** 获取指定会话的全部消息 */
export function getConversationMessages(conversationId, userId) {
  return api.get(`/conv/conversations/${conversationId}`, { params: { userId } })
}

/** 保存一条对话消息 */
export function saveConversationMessage(conversationId, data) {
  return api.post(`/conv/conversations/${conversationId}/messages`, data)
}

/** 删除指定会话 */
export function deleteConversation(conversationId, userId) {
  return api.delete(`/conv/conversations/${conversationId}`, { params: { userId } })
}

// ==================== 后台管理接口 ====================

/** 管理员登录 */
export function adminLogin(username, password) {
  return api.post('/admin/login', { username, password })
}

/** 管理员登出 */
export function adminLogout() {
  return api.post('/admin/logout')
}

/** 查询管理员登录状态 */
export function getAdminStatus() {
  return api.get('/admin/status')
}

/** 获取所有图表配置列表 */
export function getChartConfigs() {
  return api.get('/admin/charts')
}

/** 新增图表配置 */
export function createChartConfig(data) {
  return api.post('/admin/charts', data)
}

/** 修改图表配置 */
export function updateChartConfig(id, data) {
  return api.put(`/admin/charts/${id}`, data)
}

/** 删除图表配置 */
export function deleteChartConfig(id) {
  return api.delete(`/admin/charts/${id}`)
}

/** 获取可用于图表的字段列表和图表类型 */
export function getChartFields() {
  return api.get('/admin/charts/fields')
}

/** 智能生成图表数据 */
export function generateChartData(data) {
  return api.post('/admin/charts/generate', data)
}

/** 搜索图表数据（数据分析过滤） */
export function searchChartData(keyword) {
  return api.get('/admin/charts/search', { params: { keyword } })
}

/** 获取公开图表配置（无需认证，供 Dashboard 使用） */
export function getPublicChartConfigs() {
  return api.get('/data/charts')
}

/** 公开生成图表数据（无需认证，供 Dashboard 使用） */
export function generateChartDataPublic(data) {
  return api.post('/data/charts/generate', data)
}

export default api
