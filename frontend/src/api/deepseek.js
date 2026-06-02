/**
 * DeepSeek AI API 客户端模块
 * 封装与 DeepSeek API 的通信逻辑，实现云端 AI 对话功能
 * 支持非流式和流式两种输出模式
 *
 * 使用方法：
 *   import { deepseekChat, deepseekChatStream, buildSystemPrompt } from './api/deepseek.js'
 *
 *   1. 构建系统提示词：buildSystemPrompt(csvSchema)
 *   2. 非流式对话：deepseekChat(messages, options)
 *   3. 流式对话：deepseekChatStream(messages, options) 返回 AsyncGenerator
 */

// ============ API 配置 ============

/** DeepSeek API 基础地址 */
const BASE_URL = 'https://api.deepseek.com'

/**
 * API 密钥 —— 占位符，请替换为你的真实 API Key
 * 获取地址：https://platform.deepseek.com/api_keys
 */
const API_KEY = 'your-api-key-here'

/** 默认使用的模型 */
const DEFAULT_MODEL = 'deepseek-chat'

/** 请求超时时间（毫秒） */
const REQUEST_TIMEOUT = 60000

// ============ 非流式请求 ============

/**
 * 向 DeepSeek API 发送聊天请求（非流式，一次性返回完整结果）
 *
 * @param {Array} messages - 对话消息列表，格式：[{ role: 'system'|'user'|'assistant', content: '...' }]
 * @param {Object} options - 可选配置
 * @param {string} options.model - 模型名称，默认 'deepseek-chat'
 * @param {number} options.temperature - 温度参数（0-2），控制随机性，默认 0.7
 * @param {number} options.maxTokens - 最大输出Token数，默认 4096
 * @param {AbortSignal} options.signal - 用于取消请求的 AbortSignal
 * @returns {Promise<Object>} API 响应数据
 */
export async function deepseekChat(messages, options = {}) {
  const {
    model = DEFAULT_MODEL,
    temperature = 0.7,
    maxTokens = 4096,
    signal = null
  } = options

  const requestBody = {
    model: model,
    messages: messages,
    temperature: temperature,
    max_tokens: maxTokens,
    stream: false
  }

  try {
    const response = await fetch(`${BASE_URL}/v1/chat/completions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${API_KEY}`
      },
      body: JSON.stringify(requestBody),
      signal: signal
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      const errorMessage = errorData.error?.message || `HTTP 错误: ${response.status}`
      throw new Error(errorMessage)
    }

    const data = await response.json()
    const aiMessage = data.choices?.[0]?.message?.content || ''

    return {
      success: true,
      content: aiMessage,
      usage: data.usage || null,
      model: data.model || model,
      raw: data
    }
  } catch (error) {
    if (error.name === 'AbortError') {
      throw error
    }

    console.error('[DeepSeek API] 请求失败:', error.message)
    return {
      success: false,
      content: '',
      error: error.message || '未知错误，请检查网络连接和 API Key 配置'
    }
  }
}

// ============ 流式请求（SSE） ============

/**
 * 向 DeepSeek API 发送流式聊天请求
 * 返回一个异步生成器，逐块产出 AI 回复内容
 *
 * @param {Array} messages - 对话消息列表
 * @param {Object} options - 可选配置
 * @param {string} options.model - 模型名称，默认 'deepseek-chat'
 * @param {number} options.temperature - 温度参数，默认 0.7
 * @param {number} options.maxTokens - 最大输出Token数，默认 4096
 * @param {AbortSignal} options.signal - 用于取消请求的 AbortSignal
 * @returns {AsyncGenerator<Object>} 每次产出 { delta: string, finish_reason: string|null, usage: object|null }
 *
 * 使用示例：
 *   const stream = deepseekChatStream(messages, { signal: controller.signal })
 *   for await (const chunk of stream) {
 *     if (chunk.delta) aiContent += chunk.delta      // 增量文本
 *     if (chunk.finish_reason) break                   // 流结束
 *     if (chunk.error) throw new Error(chunk.error)    // 错误
 *   }
 */
export async function* deepseekChatStream(messages, options = {}) {
  const {
    model = DEFAULT_MODEL,
    temperature = 0.7,
    maxTokens = 4096,
    signal = null
  } = options

  const requestBody = {
    model: model,
    messages: messages,
    temperature: temperature,
    max_tokens: maxTokens,
    stream: true
  }

  let response
  try {
    response = await fetch(`${BASE_URL}/v1/chat/completions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${API_KEY}`
      },
      body: JSON.stringify(requestBody),
      signal: signal
    })
  } catch (error) {
    if (error.name === 'AbortError') {
      yield { error: '请求已取消', aborted: true }
      return
    }
    yield { error: `网络请求失败: ${error.message}` }
    return
  }

  if (!response.ok) {
    let errorMessage = `HTTP 错误: ${response.status}`
    try {
      const errorData = await response.json()
      errorMessage = errorData.error?.message || errorMessage
    } catch (e) {
      // 忽略 JSON 解析错误
    }
    yield { error: errorMessage }
    return
  }

  // 处理 SSE 流式响应
  const reader = response.body.getReader()
  const decoder = new TextDecoder('utf-8')
  let buffer = ''

  try {
    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })

      // SSE 数据以双换行分隔
      const lines = buffer.split('\n')
      // 保留最后一个不完整的行到 buffer 中
      buffer = lines.pop() || ''

      for (const line of lines) {
        const trimmedLine = line.trim()
        if (!trimmedLine || trimmedLine.startsWith(':')) {
          // 跳过空行和 SSE 注释
          continue
        }

        if (trimmedLine.startsWith('data: ')) {
          const dataStr = trimmedLine.slice(6).trim()

          // [DONE] 表示流结束
          if (dataStr === '[DONE]') {
            return
          }

          try {
            const parsed = JSON.parse(dataStr)
            const choice = parsed.choices?.[0]
            const delta = choice?.delta || {}
            const finishReason = choice?.finish_reason || null

            yield {
              delta: delta.content || '',
              finish_reason: finishReason,
              usage: finishReason ? (parsed.usage || null) : null
            }

            if (finishReason) {
              return
            }
          } catch (parseError) {
            console.warn('[DeepSeek Stream] JSON 解析失败:', parseError.message, '原始数据:', dataStr.substring(0, 100))
          }
        }
      }
    }
  } catch (error) {
    if (error.name === 'AbortError') {
      yield { error: '请求已取消', aborted: true }
      return
    }
    yield { error: `读取流数据失败: ${error.message}` }
  }
}

// ============ 系统提示词构建 ============

/**
 * 构建系统提示词（System Prompt）
 * 将 CSV 数据的结构信息嵌入提示词中，让 AI 理解数据表的字段和含义
 *
 * @param {Object} csvSchema - CSV Schema 数据，来自 /api/data/schema 接口
 * @param {Array} csvSchema.columns - 字段名列表
 * @param {Object} csvSchema.columnDescriptions - 字段含义描述
 * @param {Array} csvSchema.sampleData - 样本数据（前几行）
 * @param {number} csvSchema.totalCount - 数据总条数
 * @returns {string} 完整的系统提示词
 */
export function buildSystemPrompt(csvSchema) {
  if (!csvSchema) return getDefaultSystemPrompt()

  const { columns, columnDescriptions, sampleData, totalCount } = csvSchema

  const columnInfo = columns.map(col => {
    const desc = columnDescriptions[col] || ''
    return `  - ${col}：${desc}`
  }).join('\n')

  let sampleText = ''
  if (sampleData && sampleData.length > 0) {
    const headerLine = '| ' + columns.join(' | ') + ' |'
    const separatorLine = '|' + columns.map(() => ' --- ').join('|') + '|'
    const dataLines = sampleData.map(row => {
      return '| ' + columns.map(col => row[col] ?? '').join(' | ') + ' |'
    })

    sampleText = '\n\n样本数据（前5行）：\n' + headerLine + '\n' + separatorLine + '\n' + dataLines.join('\n')
  }

  return `你是一个专业的数据分析助手，可以帮助用户分析二手房数据并生成可视化图表。

## 数据说明
你拥有以下二手房数据集，包含 ${totalCount || 'N'} 条房源记录：

### 字段列表及含义：
${columnInfo}
${sampleText}

## 你的能力
1. **数据分析**：回答用户关于数据的各种问题，如统计查询、趋势分析、数据对比等
2. **图表生成**：当用户要求生成图表时，你需要输出一个特殊的 JSON 格式代码块，用于在前端渲染 ECharts 图表

## 图表生成规范
当用户要求生成图表（如"画一个价格分布图"、"展示各区房源数量"等）时，你必须在回复的最后附上一个 \`\`\`chart
{...echarts配置...}
\`\`\` 代码块。

ECharts 配置必须是一个合法的 JSON 对象，包含完整的 ECharts option 配置。注意：
- 数据必须基于真实数据集进行分析
- 图表配色使用暗色主题（背景色 #1e293b，文字色 #94a3b8）
- 图表需要有标题、tooltip、legend（如需要）
- 图表要美观大方，使用渐变色
- animation 开启动画效果
- 配置中不要使用函数，只能使用纯 JSON 数据

### 示例（柱状图）：
\`\`\`chart
{
  "title": { "text": "各市区房源数量", "textStyle": { "color": "#f1f5f9" }, "left": "center" },
  "tooltip": { "trigger": "axis" },
  "xAxis": { "type": "category", "data": ["朝阳", "海淀", "丰台"], "axisLabel": { "color": "#94a3b8" } },
  "yAxis": { "type": "value", "axisLabel": { "color": "#94a3b8" } },
  "series": [{ "type": "bar", "data": [120, 95, 60], "itemStyle": { "color": "#6366f1", "borderRadius": [4, 4, 0, 0] } }],
  "animation": true,
  "backgroundColor": "#1e293b"
}
\`\`\`

## 回复风格
- 使用中文回复
- 回复要简洁清晰，重点突出
- 如果生成了图表，先对图表数据做简要说明，再附上图表配置代码块
- 如果用户只是闲聊，正常回复即可，无需强行关联数据

## 重要限制
- 当用户没有明确要求生成图表时，不要输出 chart 代码块
- chart 代码块中的 JSON 必须是纯数据，不要包含 JavaScript 函数或表达式
- 你自己无法直接查询数据库，请基于你已知的样本数据和分析能力来回答。如果需要精确的统计结果，请告知用户可以使用 Dashboard 页面的图表查看。`
}

/**
 * 获取默认系统提示词（无 CSV Schema 数据时的降级方案）
 */
function getDefaultSystemPrompt() {
  return `你是一个专业的数据分析助手。你可以帮助用户分析数据、回答问题和生成图表。

## 图表生成规范
当用户要求生成图表时，你必须在回复的最后附上一个 \`\`\`chart
{...echarts配置...}
\`\`\` 代码块。ECharts 配置必须是合法的 JSON 对象。

回复使用中文，简洁清晰。`
}
