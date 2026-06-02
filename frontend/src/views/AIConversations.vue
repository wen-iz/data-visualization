<!--
  AIConversations.vue —— AI 对话记录页面
  展示所有用户的 AI 对话记录
-->
<template>
  <div class="conversations-page">
    <h2 class="page-title">AI 对话记录</h2>

    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>加载中...</p>
    </div>

    <div v-else-if="conversations.length === 0" class="empty-state">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="48" height="48">
        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
      </svg>
      <p>暂无 AI 对话记录</p>
    </div>

    <div v-else class="conv-list">
      <div
        v-for="conv in conversations"
        :key="conv.conversation_id"
        class="conv-card"
        :class="{ expanded: expandedId === conv.conversation_id }"
      >
        <div class="conv-header" @click="toggleExpand(conv.conversation_id)">
          <div class="conv-info">
            <h3 class="conv-title">{{ conv.title || '新对话' }}</h3>
            <span class="conv-time">{{ formatTime(conv.created_at) }}</span>
          </div>
          <div class="conv-actions">
            <span class="conv-id">ID: {{ conv.conversation_id.substring(0, 8) }}...</span>
            <button class="del-btn" @click.stop="handleDelete(conv)" title="删除">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
                <polyline points="3,6 5,6 21,6"/>
                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
              </svg>
            </button>
          </div>
        </div>

        <div v-if="expandedId === conv.conversation_id" class="conv-messages">
          <div v-if="messagesLoading" class="loading-small">
            <div class="spinner-small"></div>
          </div>
          <div v-else v-for="msg in currentMessages" :key="msg.id" class="msg-item" :class="msg.role">
            <span class="msg-role">{{ roleLabel(msg.role) }}</span>
            <div class="msg-content">{{ msg.content }}</div>
            <span class="msg-time">{{ formatTime(msg.created_at) }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getConversations, getConversationMessages, deleteConversation } from '../api/index.js'
import api from '../api/index.js'

const conversations = ref([])
const loading = ref(true)
const expandedId = ref(null)
const currentMessages = ref([])
const messagesLoading = ref(false)

function formatTime(t) {
  if (!t) return ''
  return t.replace('T', ' ').substring(0, 19)
}

function roleLabel(role) {
  const map = { user: '用户', assistant: 'AI 助手', system: '系统' }
  return map[role] || role
}

async function loadConversations() {
  loading.value = true
  try {
    const res = await api.get('/conv/conversations/all')
    if (res.code === 200) {
      conversations.value = res.data || []
    }
  } catch (e) {
    try {
      const res = await getConversations(1)
      if (res.code === 200) {
        conversations.value = res.data || []
      }
    } catch (e2) {
      console.error('加载对话记录失败', e2)
    }
  } finally {
    loading.value = false
  }
}

async function toggleExpand(convId) {
  if (expandedId.value === convId) {
    expandedId.value = null
    currentMessages.value = []
    return
  }
  expandedId.value = convId
  messagesLoading.value = true
  try {
    const res = await getConversationMessages(convId, 1)
    if (res.code === 200) {
      currentMessages.value = res.data?.messages || []
    }
  } catch (e) {
    console.error('加载消息失败', e)
  } finally {
    messagesLoading.value = false
  }
}

async function handleDelete(conv) {
  if (!confirm(`确定要删除此对话记录吗？`)) return
  try {
    const res = await deleteConversation(conv.conversation_id, 1)
    if (res.code === 200) {
      conversations.value = conversations.value.filter(c => c.conversation_id !== conv.conversation_id)
      if (expandedId.value === conv.conversation_id) {
        expandedId.value = null
        currentMessages.value = []
      }
    }
  } catch (e) {
    console.error('删除失败', e)
  }
}

onMounted(() => {
  loadConversations()
})
</script>

<style scoped>
.conversations-page {
  max-width: 900px;
  margin: 0 auto;
}

.page-title {
  font-size: 22px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 24px;
}

/* ============ 对话列表 ============ */
.conv-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.conv-card {
  background: rgba(30, 27, 75, 0.55);
  border: 1px solid rgba(139, 92, 246, 0.12);
  border-radius: var(--radius-md);
  overflow: hidden;
  transition: all 0.3s ease;
}

.conv-card:hover {
  border-color: rgba(139, 92, 246, 0.25);
}

.conv-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  cursor: pointer;
}

.conv-info {
  flex: 1;
}

.conv-title {
  font-size: 15px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.conv-time {
  font-size: 12px;
  color: var(--text-muted);
}

.conv-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.conv-id {
  font-size: 11px;
  color: var(--text-muted);
  font-family: monospace;
}

.del-btn {
  padding: 4px;
  background: transparent;
  border: 1px solid transparent;
  border-radius: 4px;
  color: var(--text-muted);
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
}

.del-btn:hover {
  color: #fca5a5;
  border-color: rgba(239, 68, 68, 0.3);
  background: rgba(239, 68, 68, 0.08);
}

/* ============ 消息列表 ============ */
.conv-messages {
  border-top: 1px solid rgba(139, 92, 246, 0.1);
  padding: 12px 20px;
  max-height: 400px;
  overflow-y: auto;
}

.msg-item {
  margin-bottom: 14px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(139, 92, 246, 0.06);
}

.msg-item:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}

.msg-role {
  display: inline-block;
  padding: 1px 8px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 500;
  margin-bottom: 6px;
}

.msg-item.user .msg-role {
  background: rgba(99, 102, 241, 0.2);
  color: #818cf8;
}

.msg-item.assistant .msg-role {
  background: rgba(16, 185, 129, 0.2);
  color: #34d399;
}

.msg-item.system .msg-role {
  background: rgba(245, 158, 11, 0.2);
  color: #fbbf24;
}

.msg-content {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
  word-break: break-word;
  white-space: pre-wrap;
}

.msg-time {
  display: block;
  margin-top: 4px;
  font-size: 11px;
  color: var(--text-muted);
}

/* ============ 状态 ============ */
.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: var(--text-muted);
}

.empty-state svg {
  margin-bottom: 12px;
  opacity: 0.3;
}

.empty-state p {
  font-size: 15px;
}

.loading-state {
  text-align: center;
  padding: 60px;
  color: var(--text-muted);
}

.spinner {
  width: 36px;
  height: 36px;
  margin: 0 auto 12px;
  border: 3px solid rgba(139, 92, 246, 0.2);
  border-top-color: #8b5cf6;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.spinner-small {
  width: 24px;
  height: 24px;
  margin: 12px auto;
  border: 2px solid rgba(139, 92, 246, 0.2);
  border-top-color: #8b5cf6;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.loading-small {
  text-align: center;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
