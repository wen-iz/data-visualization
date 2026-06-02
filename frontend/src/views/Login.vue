<!--
  Login.vue —— 登录页面
  采用现代玻璃拟态设计风格，深色渐变背景
  硬编码账号：admin / 123456
-->
<template>
  <div class="login-container">
    <!-- 背景装饰圆 -->
    <div class="bg-decoration">
      <div class="circle circle-1"></div>
      <div class="circle circle-2"></div>
      <div class="circle circle-3"></div>
      <div class="circle circle-4"></div>
    </div>

    <!-- 登录卡片 -->
    <div class="login-card">
      <!-- 顶部图标区 -->
      <div class="login-header">
        <div class="logo-icon">
          <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect x="4" y="28" width="56" height="32" rx="4" fill="url(#logoGrad)" opacity="0.9"/>
            <polygon points="32,6 4,30 60,30" fill="url(#logoGrad)" opacity="0.85"/>
            <rect x="24" y="38" width="16" height="12" rx="2" fill="#fff" opacity="0.3"/>
            <rect x="26" y="48" width="5" height="12" rx="1" fill="#fff" opacity="0.2"/>
            <rect x="33" y="48" width="5" height="12" rx="1" fill="#fff" opacity="0.2"/>
            <defs>
              <linearGradient id="logoGrad" x1="0" y1="0" x2="64" y2="64">
                <stop offset="0%" stop-color="#8b5cf6"/>
                <stop offset="100%" stop-color="#6366f1"/>
              </linearGradient>
            </defs>
          </svg>
        </div>
        <h1 class="login-title">二手房数据可视化平台</h1>
      </div>

      <!-- 表单区 -->
      <form class="login-form" @submit.prevent="handleLogin">
        <div class="form-group">
          <label class="form-label">
            <svg class="input-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
              <circle cx="12" cy="7" r="4"/>
            </svg>
            用户名
          </label>
          <input
            v-model="username"
            type="text"
            class="form-input"
            placeholder="请输入用户名"
            autocomplete="username"
            :disabled="loading"
          />
        </div>

        <div class="form-group">
          <label class="form-label">
            <svg class="input-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="11" width="18" height="11" rx="2"/>
              <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
            </svg>
            密码
          </label>
          <input
            v-model="password"
            type="password"
            class="form-input"
            placeholder="请输入密码"
            autocomplete="current-password"
            :disabled="loading"
          />
        </div>

        <!-- 错误提示 -->
        <transition name="shake">
          <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>
        </transition>

        <!-- 登录按钮 -->
        <button type="submit" class="login-btn" :disabled="loading">
          <span v-if="loading" class="btn-spinner"></span>
          <span v-else>登 录</span>
        </button>
      </form>

      <!-- 底部提示 -->
      <p class="login-footer">学文开发，咕咕嘎嘎</p>

      <!-- 管理员登录入口 -->
      <div class="admin-entry">
        <button type="button" class="admin-login-btn" @click="goToAdminLogin">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
            <path d="M12 15v2m-6 4h12a2 2 0 0 0 2-2v-6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2zm10-10V7a4 4 0 0 0-8 0v4h8z"/>
          </svg>
          管理员登录
        </button>
      </div>
    </div>

    <!-- 管理员登录弹窗 -->
    <div class="modal-overlay" v-if="showAdminModal" @click.self="showAdminModal = false">
      <div class="modal-card">
        <h2 class="modal-title">管理员登录</h2>
        <form @submit.prevent="handleAdminLogin">
          <div class="form-group">
            <label class="form-label">管理员账号</label>
            <input
              v-model="adminUsername"
              type="text"
              class="form-input"
              placeholder="请输入管理员账号"
              :disabled="adminLoading"
            />
          </div>
          <div class="form-group">
            <label class="form-label">管理员密码</label>
            <input
              v-model="adminPassword"
              type="password"
              class="form-input"
              placeholder="请输入管理员密码"
              :disabled="adminLoading"
            />
          </div>
          <transition name="shake">
            <div v-if="adminErrorMsg" class="error-msg">{{ adminErrorMsg }}</div>
          </transition>
          <div class="modal-buttons">
            <button type="button" class="modal-btn cancel-btn" @click="showAdminModal = false">取消</button>
            <button type="submit" class="modal-btn confirm-btn" :disabled="adminLoading">
              <span v-if="adminLoading" class="btn-spinner"></span>
              <span v-else>登 录</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { login, adminLogin } from '../api/index.js'

const router = useRouter()

// 普通用户表单
const username = ref('')
const password = ref('')
const loading = ref(false)
const errorMsg = ref('')

// 管理员登录
const showAdminModal = ref(false)
const adminUsername = ref('')
const adminPassword = ref('')
const adminLoading = ref(false)
const adminErrorMsg = ref('')

function goToAdminLogin() {
  showAdminModal.value = true
  adminUsername.value = ''
  adminPassword.value = ''
  adminErrorMsg.value = ''
}

async function handleAdminLogin() {
  adminErrorMsg.value = ''

  if (!adminUsername.value.trim()) {
    adminErrorMsg.value = '请输入管理员账号'
    return
  }
  if (!adminPassword.value.trim()) {
    adminErrorMsg.value = '请输入管理员密码'
    return
  }

  adminLoading.value = true
  try {
    const res = await adminLogin(adminUsername.value.trim(), adminPassword.value)
    if (res.code === 200) {
      sessionStorage.setItem('adminToken', res.data.token)
      sessionStorage.setItem('adminUsername', res.data.username)
      sessionStorage.setItem('adminId', res.data.adminId)
      showAdminModal.value = false
      router.push('/admin')
    } else {
      adminErrorMsg.value = res.message || '登录失败'
    }
  } catch (err) {
    const msg = err.response?.data?.message || '网络错误，请稍后重试'
    adminErrorMsg.value = msg
  } finally {
    adminLoading.value = false
  }
}

// 登录处理
async function handleLogin() {
  errorMsg.value = ''

  // 前端校验
  if (!username.value.trim()) {
    errorMsg.value = '请输入用户名'
    return
  }
  if (!password.value.trim()) {
    errorMsg.value = '请输入密码'
    return
  }

  loading.value = true
  try {
    const res = await login(username.value.trim(), password.value)
    if (res.code === 200) {
      // 保存登录信息到 sessionStorage
      sessionStorage.setItem('token', res.data.token)
      sessionStorage.setItem('username', res.data.username)
      sessionStorage.setItem('userId', res.data.userId)
      // 跳转到可视化大屏
      router.push('/dashboard')
    } else {
      errorMsg.value = res.message || '登录失败'
    }
  } catch (err) {
    const msg = err.response?.data?.message || '网络错误，请稍后重试'
    errorMsg.value = msg
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* ============ 容器 ============ */
.login-container {
  position: relative;
  width: 100vw;
  height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0c0a3e 0%, #1e1b4b 25%, #312e81 50%, #4c1d95 75%, #5b21b6 100%);
  overflow: hidden;
}

/* ============ 背景装饰圆 ============ */
.bg-decoration {
  position: absolute;
  width: 100%;
  height: 100%;
  top: 0;
  left: 0;
  pointer-events: none;
}

.circle {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.15;
  animation: float 8s ease-in-out infinite;
}

.circle-1 {
  width: 400px;
  height: 400px;
  background: #7c3aed;
  top: -100px;
  right: -50px;
  animation-delay: 0s;
}

.circle-2 {
  width: 300px;
  height: 300px;
  background: #a78bfa;
  bottom: -80px;
  left: -60px;
  animation-delay: -2s;
}

.circle-3 {
  width: 250px;
  height: 250px;
  background: #8b5cf6;
  top: 50%;
  left: 60%;
  animation-delay: -4s;
}

.circle-4 {
  width: 200px;
  height: 200px;
  background: #c084fc;
  top: 20%;
  left: 10%;
  animation-delay: -6s;
}

@keyframes float {
  0%, 100% { transform: translate(0, 0) scale(1); }
  25% { transform: translate(30px, -30px) scale(1.05); }
  50% { transform: translate(-20px, 20px) scale(0.95); }
  75% { transform: translate(20px, 10px) scale(1.03); }
}

/* ============ 登录卡片 ============ */
.login-card {
  position: relative;
  z-index: 2;
  width: 420px;
  max-width: 90vw;
  padding: 48px 40px;
  background: rgba(30, 27, 75, 0.65);
  border: 1px solid rgba(139, 92, 246, 0.25);
  border-radius: 24px;
  box-shadow:
    0 4px 32px rgba(0, 0, 0, 0.4),
    0 1px 0 rgba(255, 255, 255, 0.05) inset;
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  animation: fadeInUp 0.8s ease;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* ============ 登录头部 ============ */
.login-header {
  text-align: center;
  margin-bottom: 36px;
}

.logo-icon {
  width: 72px;
  height: 72px;
  margin: 0 auto 16px;
  padding: 12px;
  background: rgba(139, 92, 246, 0.12);
  border: 1px solid rgba(139, 92, 246, 0.3);
  border-radius: 20px;
  transition: transform 0.3s ease;
}

.logo-icon:hover {
  transform: scale(1.05) rotate(-5deg);
}

.logo-icon svg {
  width: 100%;
  height: 100%;
}

.login-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: 2px;
  margin-bottom: 8px;
}

.login-subtitle {
  font-size: 12px;
  color: var(--text-muted);
  letter-spacing: 1px;
  text-transform: uppercase;
}

/* ============ 表单 ============ */
.form-group {
  margin-bottom: 20px;
}

.form-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 8px;
  font-weight: 500;
}

.input-icon {
  width: 16px;
  height: 16px;
  color: #8b5cf6;
}

.form-input {
  width: 100%;
  padding: 14px 16px;
  background: rgba(12, 10, 62, 0.6);
  border: 1px solid rgba(139, 92, 246, 0.2);
  border-radius: var(--radius-md);
  color: var(--text-primary);
  font-size: 15px;
  font-family: inherit;
  transition: all 0.3s ease;
  outline: none;
}

.form-input::placeholder {
  color: var(--text-muted);
}

.form-input:focus {
  border-color: #8b5cf6;
  box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.12);
  background: rgba(12, 10, 62, 0.85);
}

.form-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* ============ 错误提示 ============ */
.error-msg {
  padding: 10px 14px;
  margin-bottom: 16px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: var(--radius-sm);
  color: #fca5a5;
  font-size: 13px;
  text-align: center;
}

/* ============ 登录按钮 ============ */
.login-btn {
  width: 100%;
  padding: 14px;
  margin-top: 8px;
  background: linear-gradient(135deg, #7c3aed, #6d28d9);
  border: none;
  border-radius: var(--radius-md);
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  font-family: inherit;
  letter-spacing: 4px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.login-btn::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(255,255,255,0.15) 0%, transparent 60%);
  opacity: 0;
  transition: opacity 0.3s ease;
}

.login-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(139, 92, 246, 0.45);
}

.login-btn:hover:not(:disabled)::before {
  opacity: 1;
}

.login-btn:active:not(:disabled) {
  transform: translateY(0);
}

.login-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

/* 按钮加载动画 */
.btn-spinner {
  display: inline-block;
  width: 20px;
  height: 20px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* ============ 底部信息 ============ */
.login-footer {
  text-align: center;
  margin-top: 24px;
  font-size: 12px;
  color: var(--text-muted);
}

.version-info {
  position: absolute;
  bottom: 24px;
  z-index: 2;
  font-size: 12px;
  color: var(--text-muted);
  letter-spacing: 1px;
}

/* ============ 响应式 ============ */
@media (max-width: 480px) {
  .login-card {
    padding: 32px 24px;
    border-radius: 16px;
  }
  .login-title {
    font-size: 20px;
  }
}

/* ============ 管理员登录按钮 ============ */
.admin-entry {
  text-align: center;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid rgba(139, 92, 246, 0.15);
}

.admin-login-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 20px;
  background: transparent;
  border: 1px solid rgba(139, 92, 246, 0.25);
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  font-size: 13px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.3s ease;
}

.admin-login-btn:hover {
  color: #a78bfa;
  border-color: rgba(139, 92, 246, 0.5);
  background: rgba(139, 92, 246, 0.08);
}

/* ============ 管理员登录弹窗 ============ */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  backdrop-filter: blur(4px);
}

.modal-card {
  width: 380px;
  max-width: 90vw;
  padding: 36px 32px;
  background: rgba(30, 27, 75, 0.9);
  border: 1px solid rgba(139, 92, 246, 0.25);
  border-radius: var(--radius-lg);
  box-shadow: 0 8px 48px rgba(0, 0, 0, 0.5);
  animation: fadeInUp 0.3s ease;
}

.modal-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  text-align: center;
  margin-bottom: 28px;
  letter-spacing: 2px;
}

.modal-buttons {
  display: flex;
  gap: 12px;
  margin-top: 20px;
}

.modal-btn {
  flex: 1;
  padding: 12px;
  border-radius: var(--radius-sm);
  font-size: 14px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.3s ease;
  border: none;
}

.cancel-btn {
  background: rgba(255, 255, 255, 0.06);
  color: var(--text-secondary);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.cancel-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: var(--text-primary);
}

.confirm-btn {
  background: linear-gradient(135deg, #7c3aed, #6d28d9);
  color: #fff;
  font-weight: 600;
}

.confirm-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 16px rgba(139, 92, 246, 0.4);
}

.confirm-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
