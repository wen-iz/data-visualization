<!--
  Admin.vue —— 后台管理主页面
  左侧栏导航 + 右侧内容区域
-->
<template>
  <div class="admin-container">
    <!-- 左侧导航栏 -->
    <aside class="admin-sidebar">
      <div class="sidebar-header">
        <svg viewBox="0 0 40 40" fill="none" width="32" height="32">
          <rect x="2" y="18" width="36" height="20" rx="3" fill="url(#sLogo)"/>
          <polygon points="20,4 2,20 38,20" fill="url(#sLogo)"/>
          <defs>
            <linearGradient id="sLogo" x1="0" y1="0" x2="40" y2="40">
              <stop stop-color="#8b5cf6"/><stop offset="1" stop-color="#6366f1"/>
            </linearGradient>
          </defs>
        </svg>
        <span class="sidebar-title">后台管理</span>
      </div>

      <nav class="sidebar-nav">
        <router-link to="/admin/charts" class="nav-item" active-class="nav-item-active">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="20" height="20">
            <rect x="3" y="3" width="7" height="7"/>
            <rect x="14" y="3" width="7" height="7"/>
            <rect x="3" y="14" width="7" height="7"/>
            <rect x="14" y="14" width="7" height="7"/>
          </svg>
          <span>可视化图表</span>
        </router-link>
        <router-link to="/admin/conversations" class="nav-item" active-class="nav-item-active">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="20" height="20">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
          <span>AI对话记录</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <span class="admin-name">{{ adminUsername }}</span>
        <button class="logout-btn" @click="handleLogout">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
            <polyline points="16,17 21,12 16,7"/>
            <line x1="21" y1="12" x2="9" y2="12"/>
          </svg>
          退出
        </button>
      </div>
    </aside>

    <!-- 右侧内容区域 -->
    <main class="admin-main">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { adminLogout } from '../api/index.js'

const router = useRouter()
const adminUsername = ref('')

onMounted(() => {
  adminUsername.value = sessionStorage.getItem('adminUsername') || '管理员'
})

async function handleLogout() {
  try {
    await adminLogout()
  } catch (e) {
    // ignore
  }
  sessionStorage.removeItem('adminToken')
  sessionStorage.removeItem('adminUsername')
  sessionStorage.removeItem('adminId')
  router.push('/login')
}
</script>

<style scoped>
.admin-container {
  display: flex;
  height: 100vh;
  background: linear-gradient(135deg, #0c0a3e 0%, #1e1b4b 25%, #312e81 50%, #4c1d95 75%, #5b21b6 100%);
}

.admin-sidebar {
  width: 220px;
  min-width: 220px;
  display: flex;
  flex-direction: column;
  background: rgba(12, 10, 62, 0.85);
  border-right: 1px solid rgba(139, 92, 246, 0.15);
  backdrop-filter: blur(12px);
}

.sidebar-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 24px 20px 20px;
  border-bottom: 1px solid rgba(139, 92, 246, 0.12);
}

.sidebar-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: 1px;
}

.sidebar-nav {
  flex: 1;
  padding: 12px 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 20px;
  margin: 2px 8px;
  color: var(--text-secondary);
  text-decoration: none;
  font-size: 14px;
  border-radius: var(--radius-sm);
  transition: all 0.2s ease;
}

.nav-item:hover {
  color: var(--text-primary);
  background: rgba(139, 92, 246, 0.08);
}

.nav-item-active {
  color: #a78bfa;
  background: rgba(139, 92, 246, 0.12);
}

.sidebar-footer {
  padding: 16px 20px;
  border-top: 1px solid rgba(139, 92, 246, 0.12);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.admin-name {
  font-size: 13px;
  color: var(--text-muted);
}

.logout-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 12px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.2);
  border-radius: var(--radius-sm);
  color: #fca5a5;
  font-size: 12px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.2s ease;
}

.logout-btn:hover {
  background: rgba(239, 68, 68, 0.2);
  color: #fecaca;
}

.admin-main {
  flex: 1;
  overflow: auto;
  padding: 24px;
}
</style>
