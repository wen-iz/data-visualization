<!--
  Wenzi.vue —— AI 文字助手对话页面
  仿 ChatGPT 风格的对话界面，集成 DeepSeek AI 云端 API
  支持流式输出、左侧历史对话栏、对话记录持久化到数据库
-->
<template>
  <div class="wenzi-page">
    <!-- 顶部导航栏 -->
    <header class="wenzi-header">
      <div class="header-left">
        <button class="back-btn" @click="goBack" title="返回大屏">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="20" height="20">
            <polyline points="15,18 9,12 15,6"/>
          </svg>
        </button>
        <div class="header-logo">
          <svg viewBox="0 0 40 40" fill="none" width="32" height="32">
            <rect x="2" y="18" width="36" height="20" rx="3" fill="url(#hLogoW)"/>
            <polygon points="20,4 2,20 38,20" fill="url(#hLogoW)"/>
            <defs>
              <linearGradient id="hLogoW" x1="0" y1="0" x2="40" y2="40">
                <stop stop-color="#8b5cf6"/><stop offset="1" stop-color="#6366f1"/>
              </linearGradient>
            </defs>
          </svg>
        </div>
        <div class="header-title">
          <h1>AI 文子助手</h1>
        </div>
      </div>
      <div class="header-right">
        <div class="schema-status" :class="{ ready: schemaReady }">
          <span class="status-dot"></span>
          {{ schemaReady ? `数据已就绪 (${totalCount} 条记录)` : '数据加载中...' }}
        </div>
        <button class="sidebar-toggle-btn" @click="toggleSidebar" title="历史对话">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
            <rect x="3" y="3" width="18" height="18" rx="2"/>
            <line x1="9" y1="3" x2="9" y2="21"/>
          </svg>
        </button>
        <button class="clear-btn" @click="clearCurrentChat" title="清空当前对话">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
            <polyline points="3,6 5,6 21,6"/>
            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
          </svg>
          清空对话
        </button>
      </div>
    </header>

    <!-- 主体区域：侧边栏 + 对话区 -->
    <div class="wenzi-body">
      <!-- 左侧历史对话栏 -->
      <aside class="sidebar" :class="{ collapsed: sidebarCollapsed }">
        <div class="sidebar-header">
          <button class="new-chat-btn" @click="startNewConversation">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
              <line x1="12" y1="5" x2="12" y2="19"/>
              <line x1="5" y1="12" x2="19" y2="12"/>
            </svg>
            新对话
          </button>
        </div>
        <div class="sidebar-list">
          <div v-if="conversationList.length === 0" class="sidebar-empty">
            暂无历史对话
          </div>
          <div
            v-for="conv in conversationList"
            :key="conv.conversation_id"
            class="sidebar-item"
            :class="{ active: conv.conversation_id === currentConversationId }"
            @click="loadConversation(conv.conversation_id)"
          >
            <div class="sidebar-item-title">{{ conv.title || '新对话' }}</div>
            <div class="sidebar-item-time">{{ formatTime(conv.created_at) }}</div>
            <button
              class="sidebar-item-delete"
              @click.stop="removeConversation(conv.conversation_id)"
              title="删除此对话"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="12" height="12">
                <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
              </svg>
            </button>
          </div>
        </div>
      </aside>

      <!-- 遮罩层（移动端点击空白关闭侧栏） -->
      <div v-if="!sidebarCollapsed" class="sidebar-overlay" @click="toggleSidebar"></div>

      <!-- 右侧对话主区域 -->
      <div class="chat-main">
        <!-- 对话内容区域 -->
        <div class="chat-container" ref="chatContainerRef">
          <!-- 欢迎页面（无对话时显示） -->
          <div v-if="messages.length === 0" class="welcome-screen">
            <div class="welcome-icon">
              <svg viewBox="0 0 80 80" fill="none" width="80" height="80">
                <circle cx="40" cy="40" r="38" stroke="url(#welcomeGrad)" stroke-width="2" fill="none"/>
                <path d="M25 30 Q40 15 55 30" stroke="url(#welcomeGrad)" stroke-width="2.5" fill="none" stroke-linecap="round"/>
                <circle cx="32" cy="38" r="3" fill="#818cf8"/>
                <circle cx="48" cy="38" r="3" fill="#06b6d4"/>
                <path d="M30 50 Q40 58 50 50" stroke="url(#welcomeGrad)" stroke-width="2" fill="none" stroke-linecap="round"/>
                <defs>
                  <linearGradient id="welcomeGrad" x1="0" y1="0" x2="80" y2="80">
                    <stop stop-color="#8b5cf6"/><stop offset="1" stop-color="#6366f1"/>
                  </linearGradient>
                </defs>
              </svg>
            </div>
            <h2>你好，我是 AI 文字助手</h2>
            <p class="welcome-desc">
              我已读取二手房数据集的结构信息，{{ totalCount ? `共 ${totalCount} 条房源记录。` : '' }}
              你可以向我提问数据分析问题，或让我生成可视化图表。
            </p>
            <div class="suggestion-chips">
              <button class="suggestion-chip" @click="sendSuggestion('帮我分析一下各市区的房源分布情况')">
                分析各市区房源分布
              </button>
              <button class="suggestion-chip" @click="sendSuggestion('帮我生成一个价格区间分布的柱状图')">
                价格区间分布图
              </button>
              <button class="suggestion-chip" @click="sendSuggestion('数据中电梯配置情况如何？帮我画个饼图')">
                电梯配置情况
              </button>
              <button class="suggestion-chip" @click="sendSuggestion('不同户型的房源数量是怎样的？')">
                户型分布统计
              </button>
            </div>
          </div>

          <!-- 消息列表 -->
          <div v-else class="messages-list">
            <TransitionGroup name="msg">
              <div
                v-for="(msg, index) in messages"
                :key="msg.id"
                class="message-row"
                :class="msg.role"
              >
                <div class="msg-avatar">
                  <template v-if="msg.role === 'user'">
                    <div class="avatar user-avatar">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
                        <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                        <circle cx="12" cy="7" r="4"/>
                      </svg>
                    </div>
                  </template>
                  <template v-else>
                    <div class="avatar ai-avatar">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
                        <polygon points="12,2 22,8.5 22,15.5 12,22 2,15.5 2,8.5"/>
                        <line x1="12" y1="22" x2="12" y2="15.5"/>
                        <polyline points="22,8.5 12,15.5 2,8.5"/>
                      </svg>
                    </div>
                  </template>
                </div>

                <div class="msg-content">
                  <div class="msg-text" v-html="renderMessageText(msg)"></div>

                  <!-- 流式输出光标 -->
                  <span v-if="msg.streaming" class="streaming-cursor">▌</span>

                  <!-- AI 思考中动画 -->
                  <div v-if="msg.typing && !msg.streaming && index === messages.length - 1" class="thinking-indicator">
                    <span class="thinking-dot"></span>
                    <span class="thinking-dot"></span>
                    <span class="thinking-dot"></span>
                  </div>

                  <!-- 图表展示区域 -->
                  <div
                    v-if="msg.chartConfig && !msg.typing"
                    class="chart-display-area glass-card"
                  >
                    <div class="chart-display-header">
                      <span class="chart-display-title">{{ msg.chartConfig.title?.text || '数据图表' }}</span>
                      <button class="chart-close-btn" @click="closeChart(index)" title="关闭图表">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14">
                          <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
                        </svg>
                      </button>
                    </div>
                    <div class="chart-display-body" :ref="el => setChartRef(el, msg.id)"></div>
                  </div>

                  <!-- Token 用量信息 -->
                  <div v-if="msg.usage && !msg.typing" class="msg-meta">
                    <span>消耗 Token：{{ msg.usage.total_tokens || '--' }}</span>
                  </div>
                </div>
              </div>
            </TransitionGroup>
          </div>

          <!-- 滑动到底部的锚点 -->
          <div ref="chatBottomRef"></div>
        </div>

        <!-- 底部输入区域 -->
        <div class="input-area">
          <div class="input-wrapper">
            <textarea
              v-model="inputText"
              class="chat-input"
              :placeholder="schemaReady ? '输入你的问题，比如「帮我分析各市区房源分布」...' : '数据加载中，请稍候...'"
              :disabled="isLoading || !schemaReady"
              rows="1"
              ref="inputRef"
              @keydown.enter="handleEnterKey"
              @input="autoResizeInput"
            ></textarea>
            <button
              class="send-btn"
              :disabled="!inputText.trim() || isLoading || !schemaReady"
              @click.stop="sendMessage"
              :title="isLoading ? 'AI 正在思考中...' : '发送消息'"
            >
              <template v-if="!isLoading">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
                  <line x1="22" y1="2" x2="11" y2="13"/>
                  <polygon points="22,2 15,22 11,13 2,9 22,2"/>
                </svg>
              </template>
              <template v-else>
                <div class="send-spinner"></div>
              </template>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { deepseekChat, deepseekChatStream, buildSystemPrompt } from '../api/deepseek.js'
import api, { getConversations, getConversationMessages, saveConversationMessage, deleteConversation } from '../api/index.js'

// ============ 路由 ============
const router = useRouter()

// ============ 全局 ECharts 对象 ============
const echarts = window.echarts

// ============ 基础状态 ============

/** 数据 Schema 就绪状态 */
const schemaReady = ref(false)

/** 数据总条数 */
const totalCount = ref(0)

/** CSV Schema 完整数据（用于构建系统提示词） */
const csvSchema = ref(null)

/** 对话消息列表 */
const messages = ref([])

/** 输入框文本 */
const inputText = ref('')

/** 是否正在等待 AI 回复 */
const isLoading = ref(false)

/** 中止控制器（用于取消请求） */
let abortController = null

/** 当前用户 ID */
const currentUserId = ref(null)

/** 当前会话 ID */
const currentConversationId = ref(null)

/** 历史会话列表 */
const conversationList = ref([])

/** 侧边栏是否折叠 */
const sidebarCollapsed = ref(true)

// ============ DOM 引用 ============

/** 对话容器引用 */
const chatContainerRef = ref(null)

/** 对话底部引用（用于自动滚动） */
const chatBottomRef = ref(null)

/** 输入框引用 */
const inputRef = ref(null)

/** 图表 DOM 引用映射表：{ messageId: HTMLElement } */
const chartRefMap = {}

/** 图表实例映射表：{ messageId: EChartsInstance } */
const chartInstances = {}

// ============ 唯一 ID 生成器 ============
let messageIdCounter = 0
function generateMessageId() {
  return `msg_${Date.now()}_${++messageIdCounter}`
}

/**
 * 生成新的会话 ID（UUID v4 简化版）
 */
function generateConversationId() {
  return 'conv_' + Date.now().toString(36) + '_' + Math.random().toString(36).substring(2, 10)
}

// ============ 生命周期 ============

onMounted(async () => {
  // 获取当前用户 ID
  currentUserId.value = sessionStorage.getItem('userId')
  if (currentUserId.value) {
    currentUserId.value = parseInt(currentUserId.value)
  }

  // 生成新会话 ID
  currentConversationId.value = generateConversationId()

  // 加载 CSV Schema 数据
  await loadCsvSchema()

  // 加载历史对话列表
  await loadConversationList()

  // 聚焦输入框
  nextTick(() => {
    if (inputRef.value) inputRef.value.focus()
  })
})

onUnmounted(() => {
  // 取消进行中的请求
  if (abortController) {
    abortController.abort()
  }
  // 销毁所有图表实例
  Object.values(chartInstances).forEach(instance => {
    if (instance) instance.dispose()
  })
})

// ============ 数据加载 ============

/**
 * 加载 CSV 数据结构信息
 */
async function loadCsvSchema() {
  try {
    const res = await api.get('/data/schema')
    if (res.code === 200 && res.data) {
      csvSchema.value = res.data
      totalCount.value = res.data.totalCount || 0
      schemaReady.value = true
      console.log('[AI助手] CSV Schema 加载成功，字段数:', res.data.columns?.length, '，总记录数:', res.data.totalCount)
    } else {
      console.warn('[AI助手] CSV Schema 加载失败:', res.message)
      schemaReady.value = true
    }
  } catch (err) {
    console.error('[AI助手] CSV Schema 加载异常:', err)
    schemaReady.value = true
  }
}

/**
 * 加载历史对话列表（按用户 ID 隔离）
 */
async function loadConversationList() {
  if (!currentUserId.value) return

  try {
    const res = await getConversations(currentUserId.value)
    if (res.code === 200 && res.data) {
      conversationList.value = res.data
    }
  } catch (err) {
    console.error('[AI助手] 加载对话列表失败:', err)
  }
}

// ============ 消息管理 ============

/**
 * 处理回车键：Enter 发送，Shift+Enter 换行
 */
function handleEnterKey(e) {
  if (e.key === 'Enter') {
    if (e.shiftKey) {
      // Shift+Enter 换行（不做特殊处理，让浏览器默认行为添加换行）
      return
    }
    // 单独 Enter 发送消息
    e.preventDefault()
    sendMessage()
  }
}

/**
 * 发送用户消息并获取 AI 回复（流式输出）
 */
async function sendMessage() {
  const text = inputText.value.trim()
  if (!text || isLoading.value || !schemaReady.value) return

  // 清空输入框
  inputText.value = ''
  resetInputHeight()

  // 添加用户消息
  const userMsg = {
    id: generateMessageId(),
    role: 'user',
    content: text,
    timestamp: Date.now(),
    chartConfig: null,
    streaming: false
  }
  messages.value.push(userMsg)

  // 保存用户消息到数据库
  await saveMessageToDb(currentConversationId.value, 'user', text)

  // 添加 AI 占位消息（显示思考动画）
  const aiMsg = {
    id: generateMessageId(),
    role: 'assistant',
    content: '',
    timestamp: Date.now(),
    chartConfig: null,
    typing: true,
    streaming: false,
    usage: null
  }
  messages.value.push(aiMsg)
  const aiMsgId = aiMsg.id

  // 滚动到底部
  await scrollToBottom()

  // 构建对话历史（不含当前占位消息）
  const chatMessages = buildChatMessages()

  // 创建中止控制器
  abortController = new AbortController()
  isLoading.value = true

  // 标记 AI 消息进入流式状态
  const msgIndex = messages.value.findIndex(m => m.id === aiMsgId)
  if (msgIndex !== -1) {
    messages.value[msgIndex].typing = false
    messages.value[msgIndex].streaming = true
  }

  // 收集完整的 AI 回复内容
  let fullContent = ''
  let finalUsage = null

  try {
    const stream = deepseekChatStream(chatMessages, {
      temperature: 0.7,
      maxTokens: 4096,
      signal: abortController.signal
    })

    for await (const chunk of stream) {
      if (chunk.error) {
        const idx = messages.value.findIndex(m => m.id === aiMsgId)
        if (idx !== -1) {
          messages.value[idx].content = `抱歉，请求失败：${chunk.error}`
          messages.value[idx].streaming = false
        }
        break
      }

      if (chunk.delta) {
        fullContent += chunk.delta
        // 实时更新 AI 消息内容
        const idx = messages.value.findIndex(m => m.id === aiMsgId)
        if (idx !== -1) {
          messages.value[idx].content = fullContent
        }
        await scrollToBottom()
      }

      if (chunk.finish_reason) {
        if (chunk.usage) {
          finalUsage = chunk.usage
        }
        break
      }
    }
  } catch (err) {
    if (err.name === 'AbortError') {
      const idx = messages.value.findIndex(m => m.id === aiMsgId)
      if (idx !== -1) {
        messages.value[idx].content = messages.value[idx].content || '请求已取消'
        messages.value[idx].streaming = false
      }
    } else {
      // 处理网络或其他异常错误
      const idx = messages.value.findIndex(m => m.id === aiMsgId)
      if (idx !== -1) {
        messages.value[idx].content = `抱歉，请求出错：${err.message || '未知错误，请重试'}`
        messages.value[idx].streaming = false
      }
    }
  }

  // 请求结束后重置状态
  isLoading.value = false
  abortController = null

  // 完成 AI 消息的最终处理
  const finalIdx = messages.value.findIndex(m => m.id === aiMsgId)
  if (finalIdx !== -1) {
    messages.value[finalIdx].streaming = false

    // 如果是正常完成的回复，解析图表配置
    if (fullContent) {
      const chartMatch = fullContent.match(/```chart\s*([\s\S]*?)```/)
      if (chartMatch) {
        try {
          const chartConfig = JSON.parse(chartMatch[1].trim())
          messages.value[finalIdx].chartConfig = chartConfig
        } catch (e) {
          console.warn('[AI助手] 图表配置 JSON 解析失败:', e)
        }
      }

      // 设置 Token 使用量
      if (finalUsage) {
        messages.value[finalIdx].usage = finalUsage
      }

      // 保存 AI 回复到数据库
      await saveMessageToDb(
        currentConversationId.value,
        'assistant',
        fullContent,
        messages.value[finalIdx].chartConfig,
        finalUsage
      )
    }

    // 刷新对话列表
    await loadConversationList()
  }

  // 渲染所有图表
  await nextTick()
  await scrollToBottom()
  renderPendingCharts()
}

// ============ 辅助函数 ============

/**
 * 构建发送给 DeepSeek API 的对话消息列表
 * 包含系统提示词和最近的对话历史（不包含当前正在生成的 AI 消息）
 */
function buildChatMessages() {
  const systemPrompt = buildSystemPrompt(csvSchema.value)

  const chatMessages = [{ role: 'system', content: systemPrompt }]

  // 添加除最后一个 AI 占位消息外的所有消息（最近 20 轮对话）
  const recentMessages = messages.value.slice(0, -1).slice(-40)
  recentMessages.forEach(msg => {
    chatMessages.push({
      role: msg.role,
      content: msg.content
    })
  })

  return chatMessages
}

/**
 * 保存对话消息到数据库
 * @param {string} conversationId - 会话ID
 * @param {string} role - 角色：user/assistant
 * @param {string} content - 消息内容
 * @param {object|null} chartConfig - 图表配置
 * @param {object|null} tokenUsage - Token使用量
 */
async function saveMessageToDb(conversationId, role, content, chartConfig = null, tokenUsage = null) {
  if (!currentUserId.value || !conversationId) return

  try {
    await saveConversationMessage(conversationId, {
      userId: currentUserId.value,
      role: role,
      content: content,
      chartConfig: chartConfig,
      tokenUsage: tokenUsage
    })
  } catch (err) {
    console.error('[AI助手] 保存消息到数据库失败:', err)
  }
}

/**
 * 滚动对话容器到底部
 */
async function scrollToBottom() {
  await nextTick()
  if (chatBottomRef.value) {
    chatBottomRef.value.scrollIntoView({ behavior: 'smooth' })
  }
}

/**
 * 重置输入框高度（清空内容后恢复为单行）
 */
function resetInputHeight() {
  if (inputRef.value) {
    inputRef.value.style.height = 'auto'
  }
}

/**
 * 自动调整输入框高度（根据内容行数自适应）
 */
function autoResizeInput() {
  const el = inputRef.value
  if (!el) return
  el.style.height = 'auto'
  el.style.height = Math.min(el.scrollHeight, 150) + 'px'
}

/**
 * 渲染消息文本（支持简单的 Markdown 语法）
 * 包括代码块、加粗、行内代码等
 */
function renderMessageText(msg) {
  let text = msg.content || ''
  if (!text) return ''

  // 转义 HTML 特殊字符，防止 XSS
  text = text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')

  // 提取并保护 chart 代码块（不在里面做 markdown 转换）
  const chartBlocks = []
  text = text.replace(/```chart\n([\s\S]*?)```/g, (match, content) => {
    const idx = chartBlocks.length
    chartBlocks.push(content.trim())
    return `___CHART_BLOCK_${idx}___`
  })

  // 处理普通代码块（非chart）
  text = text.replace(/```(\w*)\n?([\s\S]*?)```/g, '<pre class="code-block"><code>$2</code></pre>')

  // 处理行内代码
  text = text.replace(/`([^`]+)`/g, '<code class="inline-code">$1</code>')

  // 处理加粗
  text = text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')

  // 处理表格
  text = text.replace(/\|(.+)\|/g, (match) => {
    const cells = match.split('|').filter(c => c.trim()).map(c => `<td>${c.trim()}</td>`)
    return `<tr>${cells.join('')}</tr>`
  })

  // 处理标题
  text = text.replace(/^### (.+)$/gm, '<h4>$1</h4>')
  text = text.replace(/^## (.+)$/gm, '<h3>$1</h3>')
  text = text.replace(/^# (.+)$/gm, '<h2>$1</h2>')

  // 处理换行
  text = text.replace(/\n\n/g, '</p><p>')
  text = text.replace(/\n/g, '<br>')

  // 还原 chart 代码块
  text = text.replace(/___CHART_BLOCK_(\d+)___/g, (match, idx) => {
    const content = chartBlocks[parseInt(idx)] || ''
    return `<pre class="code-block"><code>${content}</code></pre>`
  })

  return '<p>' + text + '</p>'
}

/**
 * 延时渲染所有待处理的图表实例
 * 在 DOM 更新后调用，确保 chart DOM 已经存在
 */
function renderPendingCharts() {
  nextTick(() => {
    Object.keys(chartRefMap).forEach(msgId => {
      const el = chartRefMap[msgId]
      const msg = messages.value.find(m => m.id === msgId)
      if (el && msg?.chartConfig && !chartInstances[msgId]) {
        renderChart(el, msg.chartConfig, msgId)
      }
    })
  })
}

/**
 * 渲染单个 ECharts 图表
 * @param {HTMLElement} dom - 图表容器 DOM 元素
 * @param {object} option - ECharts 配置对象
 * @param {string} chartId - 图表唯一标识
 */
function renderChart(dom, option, chartId) {
  if (!echarts || !dom) return

  try {
    // 销毁旧实例
    if (chartInstances[chartId]) {
      chartInstances[chartId].dispose()
    }

    const instance = echarts.init(dom)
    instance.setOption(option, true)
    chartInstances[chartId] = instance
  } catch (err) {
    console.error('[AI助手] 图表渲染失败:', err)
  }
}

/**
 * 设置图表 DOM 引用
 * @param {HTMLElement} el - 图表容器 DOM 元素
 * @param {string} msgId - 消息ID
 */
function setChartRef(el, msgId) {
  if (el) {
    chartRefMap[msgId] = el
  }
}

// ============ 交互功能 ============

/**
 * 返回可视化大屏页面
 */
function goBack() {
  router.push('/dashboard')
}

/**
 * 点击建议话题，自动填入并发送
 * @param {string} text - 建议文本
 */
function sendSuggestion(text) {
  inputText.value = text
  sendMessage()
}

/**
 * 关闭消息中的图表展示
 * @param {number} index - 消息在列表中的索引
 */
function closeChart(index) {
  const msg = messages.value[index]
  if (msg) {
    // 销毁对应图表实例
    if (chartInstances[msg.id]) {
      chartInstances[msg.id].dispose()
      delete chartInstances[msg.id]
    }
    msg.chartConfig = null
  }
}

/**
 * 切换侧边栏显示/隐藏
 */
function toggleSidebar() {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

/**
 * 清空当前对话（不清除数据库中的记录）
 */
function clearCurrentChat() {
  messages.value = []
  // 销毁所有图表实例
  Object.keys(chartInstances).forEach(key => {
    if (chartInstances[key]) {
      chartInstances[key].dispose()
    }
  })
  Object.keys(chartInstances).forEach(key => delete chartInstances[key])
  Object.keys(chartRefMap).forEach(key => delete chartRefMap[key])

  // 生成新的会话ID
  currentConversationId.value = generateConversationId()
  sidebarCollapsed.value = true
}

/**
 * 开始新一轮对话
 */
function startNewConversation() {
  clearCurrentChat()
  nextTick(() => {
    if (inputRef.value) inputRef.value.focus()
  })
}

/**
 * 加载指定历史对话
 * @param {string} conversationId - 会话ID
 */
async function loadConversation(conversationId) {
  if (conversationId === currentConversationId.value) return

  // 保存当前对话并切换
  currentConversationId.value = conversationId

  try {
    const res = await getConversationMessages(conversationId, currentUserId.value)
    if (res.code === 200 && res.data) {
      const msgs = res.data.messages || []

      // 销毁旧图表实例
      Object.keys(chartInstances).forEach(key => {
        if (chartInstances[key]) chartInstances[key].dispose()
      })
      Object.keys(chartInstances).forEach(key => delete chartInstances[key])
      Object.keys(chartRefMap).forEach(key => delete chartRefMap[key])

      // 转换消息格式
      messages.value = msgs.map(m => ({
        id: generateMessageId(),
        role: m.role,
        content: m.content || '',
        timestamp: new Date(m.created_at).getTime(),
        chartConfig: m.chart_config || null,
        streaming: false,
        typing: false,
        usage: m.token_usage || null
      }))

      // 渲染图表
      await nextTick()
      renderPendingCharts()
    }
  } catch (err) {
    console.error('[AI助手] 加载对话失败:', err)
  }

  sidebarCollapsed.value = true
}

/**
 * 删除指定历史对话
 * @param {string} conversationId - 会话ID
 */
async function removeConversation(conversationId) {
  if (!confirm('确定要删除此对话吗？')) return

  try {
    await deleteConversation(conversationId, currentUserId.value)

    // 如果删除的是当前会话，重置
    if (conversationId === currentConversationId.value) {
      clearCurrentChat()
    }

    // 刷新列表
    await loadConversationList()
  } catch (err) {
    console.error('[AI助手] 删除对话失败:', err)
  }
}

/**
 * 格式化时间显示
 * @param {string} timeStr - 时间字符串
 * @returns {string} 格式化后的时间文本
 */
function formatTime(timeStr) {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now - date

  // 一分钟内
  if (diff < 60000) return '刚刚'
  // 一小时内
  if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'
  // 今天
  if (date.toDateString() === now.toDateString()) {
    return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  }
  // 昨天
  const yesterday = new Date(now)
  yesterday.setDate(yesterday.getDate() - 1)
  if (date.toDateString() === yesterday.toDateString()) {
    return '昨天 ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  }
  // 更早
  return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' }) + ' ' +
    date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}
</script>

<style scoped>
/* ============ 页面容器 ============ */
.wenzi-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background:
    radial-gradient(ellipse at 20% 0%, rgba(124, 58, 237, 0.08) 0%, transparent 50%),
    radial-gradient(ellipse at 80% 100%, rgba(99, 102, 241, 0.06) 0%, transparent 50%),
    linear-gradient(135deg, #0c0a3e 0%, #1e1b4b 25%, #312e81 50%, #4c1d95 75%, #5b21b6 100%);
  overflow: hidden;
}

/* ============ 顶部导航栏 ============ */
.wenzi-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 20px;
  background: rgba(12, 10, 62, 0.85);
  border-bottom: 1px solid rgba(139, 92, 246, 0.2);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  z-index: 100;
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  background: rgba(139, 92, 246, 0.12);
  border: 1px solid rgba(139, 92, 246, 0.25);
  border-radius: var(--radius-sm);
  color: #c4b5fd;
  cursor: pointer;
  transition: all 0.25s ease;
}

.back-btn:hover {
  background: rgba(139, 92, 246, 0.22);
  border-color: rgba(139, 92, 246, 0.45);
}

.header-title h1 {
  font-size: 17px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: 2px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.schema-status {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  color: var(--text-muted);
  background: rgba(245, 158, 11, 0.1);
  border: 1px solid rgba(245, 158, 11, 0.2);
}

.schema-status.ready {
  color: #34d399;
  background: rgba(16, 185, 129, 0.08);
  border-color: rgba(16, 185, 129, 0.2);
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #f59e0b;
  animation: pulse 2s infinite;
}

.schema-status.ready .status-dot {
  background: #10b981;
}

.sidebar-toggle-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  background: rgba(139, 92, 246, 0.12);
  border: 1px solid rgba(139, 92, 246, 0.25);
  border-radius: var(--radius-sm);
  color: #c4b5fd;
  cursor: pointer;
  transition: all 0.25s ease;
}

.sidebar-toggle-btn:hover {
  background: rgba(139, 92, 246, 0.22);
}

.clear-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.2);
  border-radius: var(--radius-sm);
  color: #fca5a5;
  font-size: 13px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.25s ease;
}

.clear-btn:hover {
  background: rgba(239, 68, 68, 0.2);
  border-color: rgba(239, 68, 68, 0.4);
}

/* ============ 主体区域 ============ */
.wenzi-body {
  display: flex;
  flex: 1;
  overflow: hidden;
  position: relative;
}

/* ============ 左侧历史对话栏 ============ */
.sidebar {
  width: 280px;
  flex-shrink: 0;
  background: rgba(12, 10, 62, 0.7);
  border-right: 1px solid rgba(139, 92, 246, 0.12);
  display: flex;
  flex-direction: column;
  transition: all 0.3s ease;
  overflow: hidden;
}

.sidebar.collapsed {
  width: 0;
  border-right: none;
}

.sidebar-header {
  padding: 14px 16px;
  flex-shrink: 0;
}

.new-chat-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  padding: 10px;
  background: rgba(139, 92, 246, 0.1);
  border: 1px solid rgba(139, 92, 246, 0.25);
  border-radius: var(--radius-sm);
  color: #c4b5fd;
  font-size: 14px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.25s ease;
}

.new-chat-btn:hover {
  background: rgba(139, 92, 246, 0.2);
  border-color: rgba(139, 92, 246, 0.4);
}

.sidebar-list {
  flex: 1;
  overflow-y: auto;
  padding: 0 8px 8px;
}

.sidebar-empty {
  text-align: center;
  padding: 40px 16px;
  color: var(--text-muted);
  font-size: 13px;
}

.sidebar-item {
  position: relative;
  padding: 12px 14px;
  margin-bottom: 4px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid transparent;
}

.sidebar-item:hover {
  background: rgba(139, 92, 246, 0.1);
}

.sidebar-item.active {
  background: rgba(139, 92, 246, 0.15);
  border-color: rgba(139, 92, 246, 0.3);
}

.sidebar-item-title {
  font-size: 13px;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-bottom: 4px;
}

.sidebar-item-time {
  font-size: 11px;
  color: var(--text-muted);
}

.sidebar-item-delete {
  position: absolute;
  top: 8px;
  right: 8px;
  display: none;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  background: rgba(239, 68, 68, 0.15);
  border: none;
  border-radius: 4px;
  color: #fca5a5;
  cursor: pointer;
  transition: all 0.2s ease;
}

.sidebar-item:hover .sidebar-item-delete {
  display: flex;
}

.sidebar-item-delete:hover {
  background: rgba(239, 68, 68, 0.3);
}

/* ============ 遮罩层 ============ */
.sidebar-overlay {
  display: none;
}

@media (max-width: 768px) {
  .sidebar-overlay {
    display: block;
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 50;
  }

  .sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    z-index: 60;
  }
}

/* ============ 对话主区域 ============ */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  overflow: hidden;
}

/* ============ 对话内容区域 ============ */
.chat-container {
  flex: 1;
  overflow-y: auto;
  padding: 20px 24px;
  scroll-behavior: smooth;
}

/* ============ 欢迎页面 ============ */
.welcome-screen {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  text-align: center;
  padding: 20px;
}

.welcome-icon {
  margin-bottom: 20px;
  opacity: 0.8;
}

.welcome-screen h2 {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.welcome-desc {
  font-size: 14px;
  color: var(--text-secondary);
  max-width: 480px;
  line-height: 1.6;
  margin-bottom: 24px;
}

.suggestion-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
  max-width: 540px;
}

.suggestion-chip {
  padding: 10px 18px;
  background: rgba(139, 92, 246, 0.1);
  border: 1px solid rgba(139, 92, 246, 0.25);
  border-radius: 20px;
  color: #c4b5fd;
  font-size: 13px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.25s ease;
}

.suggestion-chip:hover {
  background: rgba(139, 92, 246, 0.2);
  border-color: rgba(139, 92, 246, 0.45);
  transform: translateY(-1px);
}

/* ============ 消息列表 ============ */
.messages-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
  padding-bottom: 20px;
}

.message-row {
  display: flex;
  gap: 14px;
  max-width: 85%;
  animation: fadeInUp 0.3s ease;
}

.message-row.user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.message-row.assistant {
  align-self: flex-start;
}

.msg-avatar {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-avatar {
  background: linear-gradient(135deg, #8b5cf6, #7c3aed);
  color: #fff;
}

.ai-avatar {
  background: linear-gradient(135deg, #6366f1, #4f46e5);
  color: #fff;
}

.msg-content {
  flex: 1;
  min-width: 0;
}

.msg-text {
  padding: 12px 16px;
  border-radius: 14px;
  font-size: 14px;
  line-height: 1.7;
  word-wrap: break-word;
  overflow-wrap: break-word;
}

.message-row.user .msg-text {
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.25), rgba(124, 58, 237, 0.15));
  border: 1px solid rgba(139, 92, 246, 0.3);
  border-radius: 14px 4px 14px 14px;
  color: var(--text-primary);
}

.message-row.assistant .msg-text {
  background: rgba(30, 27, 75, 0.6);
  border: 1px solid rgba(139, 92, 246, 0.2);
  border-radius: 4px 14px 14px 14px;
  color: var(--text-primary);
}

.msg-text :deep(h2) {
  font-size: 17px;
  font-weight: 700;
  margin: 12px 0 6px;
  color: #c4b5fd;
}

.msg-text :deep(h3) {
  font-size: 15px;
  font-weight: 600;
  margin: 10px 0 4px;
  color: #ddd6fe;
}

.msg-text :deep(h4) {
  font-size: 14px;
  font-weight: 600;
  margin: 8px 0 4px;
  color: #ede9fe;
}

.msg-text :deep(p) {
  margin: 0 0 6px;
}

.msg-text :deep(strong) {
  color: #ddd6fe;
  font-weight: 600;
}

.msg-text :deep(.code-block) {
  display: block;
  padding: 12px 16px;
  margin: 8px 0;
  background: rgba(12, 10, 62, 0.8);
  border: 1px solid rgba(139, 92, 246, 0.25);
  border-radius: var(--radius-sm);
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.5;
  overflow-x: auto;
  color: #e2e8f0;
}

.msg-text :deep(.inline-code) {
  padding: 2px 6px;
  background: rgba(139, 92, 246, 0.18);
  border-radius: 4px;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 0.9em;
  color: #c4b5fd;
}

.msg-meta {
  margin-top: 6px;
  font-size: 11px;
  color: var(--text-muted);
}

/* 流式输出光标效果 */
.streaming-cursor {
  display: inline;
  color: #a78bfa;
  font-weight: bold;
  animation: blink 0.8s infinite;
}

@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}

/* AI 思考中动画 */
.thinking-indicator {
  display: flex;
  gap: 5px;
  padding: 6px 0;
}

.thinking-dot {
  width: 7px;
  height: 7px;
  background: #a78bfa;
  border-radius: 50%;
  animation: thinkingBounce 1.2s ease-in-out infinite;
}

.thinking-dot:nth-child(2) {
  animation-delay: 0.2s;
}

.thinking-dot:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes thinkingBounce {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.4;
  }
  30% {
    transform: translateY(-8px);
    opacity: 1;
  }
}

/* 消息过渡动画 */
.msg-enter-active {
  transition: all 0.3s ease;
}

.msg-leave-active {
  transition: all 0.3s ease;
}

.msg-enter-from {
  opacity: 0;
  transform: translateY(12px);
}

.msg-leave-to {
  opacity: 0;
}

/* ============ 图表展示区域 ============ */
.chart-display-area {
  margin-top: 10px;
  overflow: hidden;
}

.chart-display-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 14px;
  border-bottom: 1px solid rgba(99, 102, 241, 0.15);
}

.chart-display-title {
  font-size: 13px;
  font-weight: 600;
  color: #c4b5fd;
}

.chart-close-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  background: rgba(239, 68, 68, 0.1);
  border: none;
  border-radius: 4px;
  color: #fca5a5;
  cursor: pointer;
  transition: all 0.2s ease;
}

.chart-close-btn:hover {
  background: rgba(239, 68, 68, 0.25);
}

.chart-display-body {
  width: 100%;
  height: 340px;
  min-height: 280px;
}

/* ============ 底部输入区域 ============ */
.input-area {
  flex-shrink: 0;
  padding: 14px 24px 18px;
  background: rgba(12, 10, 62, 0.85);
  border-top: 1px solid rgba(139, 92, 246, 0.15);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
}

.input-wrapper {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  max-width: 900px;
  margin: 0 auto;
}

.chat-input {
  flex: 1;
  padding: 12px 16px;
  background: rgba(30, 27, 75, 0.6);
  border: 1px solid rgba(139, 92, 246, 0.25);
  border-radius: 14px;
  color: var(--text-primary);
  font-size: 14px;
  font-family: inherit;
  line-height: 1.5;
  resize: none;
  outline: none;
  transition: all 0.3s ease;
  max-height: 150px;
  overflow-y: auto;
}

.chat-input:focus {
  border-color: rgba(139, 92, 246, 0.55);
  box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.1);
  background: rgba(30, 27, 75, 0.85);
}

.chat-input::placeholder {
  color: var(--text-muted);
}

.chat-input:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.send-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  background: linear-gradient(135deg, #7c3aed, #6d28d9);
  border: none;
  border-radius: 12px;
  color: #fff;
  cursor: pointer;
  transition: all 0.3s ease;
  flex-shrink: 0;
}

.send-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #8b5cf6, #7c3aed);
  box-shadow: 0 4px 16px rgba(139, 92, 246, 0.45);
  transform: translateY(-1px);
}

.send-btn:active:not(:disabled) {
  transform: translateY(0);
}

.send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.send-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* ============ 响应式 ============ */
@media (max-width: 768px) {
  .chat-container {
    padding: 14px 12px;
  }

  .input-area {
    padding: 10px 12px 14px;
  }

  .message-row {
    max-width: 95%;
  }

  .suggestion-chips {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>