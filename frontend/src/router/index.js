/**
 * Vue Router 路由配置
 * 两个核心页面：登录页 / 可视化大屏页
 */
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录 - 二手房数据可视化平台' }
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('../views/Dashboard.vue'),
    meta: { title: '可视化大屏 - 二手房数据可视化平台', requiresAuth: true }
  },
  {
    path: '/wenzi',
    name: 'Wenzi',
    component: () => import('../views/Wenzi.vue'),
    meta: { title: 'AI 文字助手 - 二手房数据可视化平台', requiresAuth: true }
  },
  {
    path: '/admin',
    name: 'Admin',
    component: () => import('../views/Admin.vue'),
    meta: { title: '后台管理 - 二手房数据可视化平台', requiresAdmin: true },
    redirect: '/admin/charts',
    children: [
      {
        path: 'charts',
        name: 'AdminCharts',
        component: () => import('../views/ChartManagement.vue'),
        meta: { title: '可视化图表管理 - 后台管理' }
      },
      {
        path: 'conversations',
        name: 'AdminConversations',
        component: () => import('../views/AIConversations.vue'),
        meta: { title: 'AI对话记录 - 后台管理' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫：检查登录状态（通过 sessionStorage 中的 token）
router.beforeEach((to, from, next) => {
  document.title = to.meta.title || '二手房数据可视化平台'

  if (to.meta.requiresAdmin) {
    const adminToken = sessionStorage.getItem('adminToken')
    if (!adminToken) {
      next('/login')
    } else {
      next()
    }
  } else if (to.meta.requiresAuth) {
    const token = sessionStorage.getItem('token')
    if (!token) {
      next('/login')
    } else {
      next()
    }
  } else {
    next()
  }
})

export default router
