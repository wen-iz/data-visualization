/**
 * Vue 应用入口
 * 初始化 Vue 实例、路由、全局样式
 */
import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import './style.css'

const app = createApp(App)
app.use(router)
app.mount('#app')
