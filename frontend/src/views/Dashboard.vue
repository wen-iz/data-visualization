<!--
  Dashboard.vue —— 可视化大屏主页面
  采用暗色主题 + 玻璃拟态卡片布局
  包含数据总览卡片、各类统计图表、词云图
-->
<template>
  <div class="dashboard">
    <!-- 顶部导航栏 -->
    <header class="dashboard-header">
      <div class="header-left">
        <div class="header-logo">
          <svg viewBox="0 0 40 40" fill="none" width="36" height="36">
            <rect x="2" y="18" width="36" height="20" rx="3" fill="url(#hLogo)"/>
            <polygon points="20,4 2,20 38,20" fill="url(#hLogo)"/>
            <defs>
              <linearGradient id="hLogo" x1="0" y1="0" x2="40" y2="40">
                <stop stop-color="#8b5cf6"/><stop offset="1" stop-color="#6366f1"/>
              </linearGradient>
            </defs>
          </svg>
        </div>
        <div class="header-title">
          <h1>二手房数据可视化平台</h1>
        </div>
      </div>
      
      <div class="header-right">
        <!-- AI 文字助手按钮 -->
        <button class="ai-btn" @click="goToWenzi" title="AI 文字助手">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
            <polygon points="12,2 22,8.5 22,15.5 12,22 2,15.5 2,8.5"/>
            <line x1="12" y1="22" x2="12" y2="15.5"/>
            <polyline points="22,8.5 12,15.5 2,8.5"/>
          </svg>
          文子 AI 助手
        </button>
        <!-- 导出图表按钮 -->
        <button class="export-btn" @click="handleExportAll" :disabled="exporting">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
            <polyline points="7,10 12,15 17,10"/>
            <line x1="12" y1="15" x2="12" y2="3"/>
          </svg>
          {{ exporting ? '导出中...' : '导出图表' }}
        </button>
        <span class="user-name">{{ username }}</span>
        <button class="logout-btn" @click="handleLogout">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
            <polyline points="16,17 21,12 16,7"/>
            <line x1="21" y1="12" x2="9" y2="12"/>
          </svg>
          退出
        </button>
      </div>
    </header>

    <!-- 主内容区域 -->
    <main class="dashboard-content" v-if="!loading">
      <!-- 第一行：数据总览卡片 -->
      <section class="row summary-row">
        <SummaryCards :data="summaryData" />
      </section>

      <!-- 第二行：市区柱状图 + 电梯饼图 -->
      <section class="row two-col">
        <div class="col col-7 glass-card chart-card fade-in-up" style="animation-delay: 0.1s">
          <div class="chart-header">
            <h3>{{ builtinTitles.districtBar }}</h3>
          </div>
          <div class="chart-body" ref="districtChartRef"></div>
        </div>
        <div class="col col-5 glass-card chart-card fade-in-up" style="animation-delay: 0.2s">
          <div class="chart-header">
            <h3>{{ builtinTitles.elevatorPie }}</h3>
          </div>
          <div class="chart-body" ref="elevatorChartRef"></div>
        </div>
      </section>

      <!-- 第三行：价格区间 + 面积区间 -->
      <section class="row two-col">
        <div class="col col-6 glass-card chart-card fade-in-up" style="animation-delay: 0.3s">
          <div class="chart-header">
            <h3>{{ builtinTitles.priceBar }}</h3>
          </div>
          <div class="chart-body" ref="priceChartRef"></div>
        </div>
        <div class="col col-6 glass-card chart-card fade-in-up" style="animation-delay: 0.4s">
          <div class="chart-header">
            <h3>{{ builtinTitles.areaBar }}</h3>
          </div>
          <div class="chart-body" ref="areaChartRef"></div>
        </div>
      </section>

      <!-- 第四行：词云图 -->
      <section class="row single-col">
        <div class="col col-12 glass-card chart-card fade-in-up" style="animation-delay: 0.5s">
          <div class="chart-header">
            <h3>{{ builtinTitles.wordcloud }}</h3>
          </div>
          <div class="chart-body chart-body-lg" ref="wordCloudRef"></div>
        </div>
      </section>

      <!-- 第五行：户型 + 装修 + 朝向 -->
      <section class="row three-col">
        <div class="col col-4 glass-card chart-card fade-in-up" style="animation-delay: 0.6s">
          <div class="chart-header">
            <h3>{{ builtinTitles.roomTypeBar }}</h3>
          </div>
          <div class="chart-body" ref="roomTypeRef"></div>
        </div>
        <div class="col col-4 glass-card chart-card fade-in-up" style="animation-delay: 0.7s">
          <div class="chart-header">
            <h3>{{ builtinTitles.decorationRose }}</h3>
          </div>
          <div class="chart-body" ref="decorationRef"></div>
        </div>
        <div class="col col-4 glass-card chart-card fade-in-up" style="animation-delay: 0.8s">
          <div class="chart-header">
            <h3>{{ builtinTitles.orientationRose }}</h3>
          </div>
          <div class="chart-body" ref="orientationRef"></div>
        </div>
      </section>

      <!-- 第六行：年份 + 楼层 -->
      <section class="row two-col">
        <div class="col col-6 glass-card chart-card fade-in-up" style="animation-delay: 0.9s">
          <div class="chart-header">
            <h3>{{ builtinTitles.yearBar }}</h3>
          </div>
          <div class="chart-body" ref="yearChartRef"></div>
        </div>
        <div class="col col-6 glass-card chart-card fade-in-up" style="animation-delay: 1s">
          <div class="chart-header">
            <h3>{{ builtinTitles.floorBar }}</h3>
          </div>
          <div class="chart-body" ref="floorChartRef"></div>
        </div>
      </section>

      <!-- 第七行及之后：后台管理新增的动态图表 -->
      <section v-for="row in dynamicChartRows" :key="'dynrow-' + row[0].id" class="row two-col">
        <div
          v-for="chart in row"
          :key="chart.id"
          class="col col-6 glass-card chart-card fade-in-up"
          style="animation-delay: 0.1s"
        >
          <div class="chart-header">
            <h3>{{ chart.title }}</h3>
          </div>
          <div :ref="el => setDynamicChartRef(chart.id, el)" class="chart-body"></div>
        </div>
      </section>
    </main>

    <!-- 加载中 -->
    <div v-else class="loading-screen">
      <div class="loading-spinner"></div>
      <p>数据加载中...</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import {
  getSummary, getDistrict, getElevator, getPriceRange, getAreaRange,
  getDecoration, getYear, getRoomType, getOrientation, getFloor,
  exportCharts, getPublicChartConfigs, generateChartDataPublic
} from '../api/index.js'
import SummaryCards from '../components/charts/SummaryCards.vue'

// 使用全局 echarts 对象（由 public/echarts.js 和词云CDN脚本注入到 window）
// 必须在所有 import 之后获取，确保 import 语句先完成
const echarts = window.echarts

const router = useRouter()

// ============ 基础状态 ============
const loading = ref(true)
const username = ref(sessionStorage.getItem('username') || 'admin')
const currentTime = ref('')
let timeTimer = null

// 导出状态
const exporting = ref(false)

// 图表 key 与中文名称的映射（用于导出时的文件名）
const chartNameMap = {
  district: '各市区房源分布',
  elevator: '电梯配置情况',
  price: '价格区间分布',
  area: '面积区间分布',
  wordcloud: '市区热度词云',
  roomType: '户型分布',
  decoration: '装修情况',
  orientation: '房屋朝向',
  year: '建成年份分布',
  floor: '楼层区间分布'
}

// 数据总览
const summaryData = ref({})

// 存储所有 API 返回的原始数据（加载后用 watch 驱动图表渲染）
const rawDataCache = ref(null)

// 图表 DOM 引用
const districtChartRef = ref(null)
const elevatorChartRef = ref(null)
const priceChartRef = ref(null)
const areaChartRef = ref(null)
const wordCloudRef = ref(null)
const roomTypeRef = ref(null)
const decorationRef = ref(null)
const orientationRef = ref(null)
const yearChartRef = ref(null)
const floorChartRef = ref(null)

// 图表实例集合
const chartInstances = {}

// 动态图表（后台管理新增的图表）
const dynamicCharts = ref([])
const dynamicChartRefs = {}
const dynamicChartInstances = {}
let dynamicChartsRendered = false

// 内置图表（用 (x_field, chart_type) 配对识别，修改标题后仍可正确关联）
const BUILTIN_PATTERNS = [
  { key: 'districtBar',     x_field: 'district',    chart_type: 'bar',       defaultTitle: '各市区房源分布' },
  { key: 'elevatorPie',     x_field: 'elevator',    chart_type: 'pie',       defaultTitle: '电梯配置情况' },
  { key: 'priceBar',        x_field: 'price',       chart_type: 'bar',       defaultTitle: '价格区间分布（万元）' },
  { key: 'areaBar',         x_field: 'area',        chart_type: 'bar',       defaultTitle: '面积区间分布（㎡）' },
  { key: 'wordcloud',       x_field: 'district',    chart_type: 'wordcloud', defaultTitle: '市区热度词云' },
  { key: 'roomTypeBar',     x_field: 'room_type',   chart_type: 'bar',       defaultTitle: '户型分布 Top 10' },
  { key: 'decorationRose',  x_field: 'decoration',  chart_type: 'rose',      defaultTitle: '装修情况' },
  { key: 'orientationRose', x_field: 'orientation', chart_type: 'rose',      defaultTitle: '房屋朝向' },
  { key: 'yearBar',         x_field: 'year',        chart_type: 'bar',       defaultTitle: '建成年份分布' },
  { key: 'floorBar',        x_field: 'floor',       chart_type: 'bar',       defaultTitle: '楼层区间分布' }
]

const builtinTitles = ref({
  districtBar: '各市区房源分布',
  elevatorPie: '电梯配置情况',
  priceBar: '价格区间分布（万元）',
  areaBar: '面积区间分布（㎡）',
  wordcloud: '市区热度词云',
  roomTypeBar: '户型分布 Top 10',
  decorationRose: '装修情况',
  orientationRose: '房屋朝向',
  yearBar: '建成年份分布',
  floorBar: '楼层区间分布'
})

function setDynamicChartRef(chartId, el) {
  if (el) {
    dynamicChartRefs[chartId] = el
  }
}

const dynamicChartRows = computed(() => {
  const charts = dynamicCharts.value
  if (!charts || charts.length === 0) return []
  const rows = []
  for (let i = 0; i < charts.length; i += 2) {
    rows.push(charts.slice(i, i + 2))
  }
  return rows
})

// 标记图表是否已渲染
let chartsRendered = false

// ============ 时间更新 ============
function updateTime() {
  const now = new Date()
  currentTime.value = now.toLocaleTimeString('zh-CN', { hour12: false })
}

// ============ 退出登录 ============
function handleLogout() {
  sessionStorage.removeItem('token')
  sessionStorage.removeItem('username')
  router.push('/login')
}

// ============ 跳转到 AI 助手 ============
function goToWenzi() {
  router.push('/wenzi')
}

// ============ 导出所有图表为 PNG 图片 ============
async function handleExportAll() {
  // 防止重复点击
  if (exporting.value) return

  // 检查是否有图表实例
  const instanceKeys = Object.keys(chartInstances)
  if (instanceKeys.length === 0) {
    alert('暂无图表数据，请等待数据加载完成后再导出')
    return
  }

  exporting.value = true

  try {
    // 收集所有图表的 base64 图片数据
    const charts = []
    for (const key of instanceKeys) {
      const instance = chartInstances[key]
      if (!instance || typeof instance.getDataURL !== 'function') continue

      // 使用 ECharts 的 getDataURL 方法获取 PNG 格式的 base64 数据
      // pixelRatio: 2 可导出高清图片，backgroundColor 设置背景色与暗色主题一致
      const imageData = instance.getDataURL({
        type: 'png',
        pixelRatio: 2,
        backgroundColor: '#1e1b4b'
      })

      // 从映射表中获取中文名称，未匹配则使用 key
      const fileName = chartNameMap[key] || key

      charts.push({
        imageData: imageData,
        fileName: fileName
      })
    }

    if (charts.length === 0) {
      alert('无法获取图表数据，请稍后重试')
      exporting.value = false
      return
    }

    // 调用后端批量导出接口
    const result = await exportCharts(charts)

    if (result.code === 200) {
      const count = result.data?.totalCount || 0
      alert(`成功导出 ${count} 张图表图片到项目根目录下的 images 文件夹！`)
    } else {
      alert('导出失败：' + (result.message || '未知错误'))
    }
  } catch (err) {
    console.error('[导出图表] 失败:', err)
    alert('导出图表时发生错误，请检查网络连接和后端服务是否正常')
  } finally {
    exporting.value = false
  }
}

// ============ 挂载单个 ECharts 图表 ============
function initChart(refKey, option) {
  // 从 ref 直接获取 DOM 元素（不再依赖 _doms 缓存）
  const refMap = {
    district: districtChartRef,
    elevator: elevatorChartRef,
    price: priceChartRef,
    area: areaChartRef,
    wordcloud: wordCloudRef,
    roomType: roomTypeRef,
    decoration: decorationRef,
    orientation: orientationRef,
    year: yearChartRef,
    floor: floorChartRef
  }
  const domRef = refMap[refKey]
  if (!domRef || !domRef.value) {
    console.warn('[图表] DOM 未就绪:', refKey)
    return
  }
  const dom = domRef.value
  // 先销毁旧实例（如果存在）
  if (chartInstances[refKey]) {
    chartInstances[refKey].dispose()
    chartInstances[refKey] = null
  }
  const instance = echarts.init(dom)
  chartInstances[refKey] = instance
  instance.setOption(option, true)
}

// ============ 图表配置生成函数 ============

/** 市区柱状图 */
function buildDistrictChart(data) {
  const names = data.map(d => d.name)
  const counts = data.map(d => d.count)
  return {
    animation: true,
    animationDuration: 800,
    animationEasing: 'cubicInOut',
    animationDurationUpdate: 600,
    animationEasingUpdate: 'cubicInOut',
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '8%', bottom: '8%', top: '5%', containLabel: true },
    xAxis: {
      type: 'category',
      data: names,
      axisLabel: { color: '#94a3b8', fontSize: 11, rotate: 30 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    yAxis: {
      type: 'value',
      name: '房源数',
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }
    },
    series: [{
      type: 'bar',
      data: counts,
      animationDelay: function (idx) { return idx * 50 },
      itemStyle: {
        borderRadius: [4, 4, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#a78bfa' },
          { offset: 1, color: '#7c3aed' }
        ])
      },
      emphasis: {
        itemStyle: { color: '#c4b5fd' }
      }
    }]
  }
}

/** 电梯饼图 */
function buildElevatorChart(data) {
  const list = data.distribution || []
  return {
    animation: true,
    animationDuration: 800,
    animationEasing: 'cubicInOut',
    animationType: 'scale',
    animationTypeUpdate: 'expansion',
    tooltip: { trigger: 'item', formatter: '{b}: {c} 套 ({d}%)' },
    legend: {
      bottom: 0,
      textStyle: { color: '#94a3b8' }
    },
    series: [{
      type: 'pie',
      radius: ['45%', '70%'],
      center: ['50%', '45%'],
      avoidLabelOverlap: false,
      animationDuration: 1000,
      animationEasing: 'cubicInOut',
      itemStyle: { borderRadius: 6, borderColor: 'transparent', borderWidth: 3 },
      label: { show: true, color: '#94a3b8', formatter: '{b}\n{d}%' },
      emphasis: { label: { fontSize: 16, fontWeight: 'bold' } },
      data: list.map(item => ({
        name: item.name,
        value: item.count,
        itemStyle: {
          color: item.name === '有电梯'
            ? new echarts.graphic.LinearGradient(0, 0, 1, 1, [{ offset: 0, color: '#8b5cf6' }, { offset: 1, color: '#a78bfa' }])
            : new echarts.graphic.LinearGradient(0, 0, 1, 1, [{ offset: 0, color: '#6366f1' }, { offset: 1, color: '#818cf8' }])
        }
      }))
    }]
  }
}

/** 区间柱状图 */
function buildRangeChart(data, field) {
  const dist = data.distribution || []
  return {
    animation: true,
    animationDuration: 800,
    animationEasing: 'cubicInOut',
    animationDurationUpdate: 600,
    animationEasingUpdate: 'cubicInOut',
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '6%', bottom: '5%', top: '5%', containLabel: true },
    xAxis: {
      type: 'category',
      data: dist.map(d => d.label),
      axisLabel: { color: '#94a3b8', fontSize: 10, rotate: field === 'price' ? 25 : 0 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    yAxis: {
      type: 'value',
      name: '房源数',
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }
    },
    series: [{
      type: 'bar',
      data: dist.map(d => d.count),
      animationDelay: function (idx) { return idx * 50 },
      itemStyle: {
        borderRadius: [4, 4, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#6366f1' },
          { offset: 1, color: '#4f46e5' }
        ])
      }
    }]
  }
}

/** 词云图（带悬浮聚焦模糊效果） */
function buildWordCloud(data) {
  return {
    tooltip: { show: true, formatter: '{b}: {c} 套' },
    series: [{
      type: 'wordCloud',
      shape: 'circle',
      left: 'center',
      top: 'center',
      width: '90%',
      height: '90%',
      sizeRange: [16, 60],
      rotationRange: [-45, 45],
      rotationStep: 45,
      gridSize: 8,
      drawOutOfBound: false,
      layoutAnimation: true,
      textStyle: {
        fontFamily: 'Noto Sans SC, sans-serif',
        fontWeight: 'bold',
        color: function () {
          const colors = [
            '#8b5cf6', '#a78bfa', '#7c3aed', '#6366f1',
            '#818cf8', '#4f46e5', '#c084fc', '#e879f9',
            '#c4b5fd', '#6d28d9', '#5b21b6', '#4338ca',
            '#a855f7', '#d8b4fe', '#ddd6fe'
          ]
          return colors[Math.floor(Math.random() * colors.length)]
        }
      },
      // 悬浮高亮样式
      emphasis: {
        focus: 'self',
        scale: 1.3,
        textStyle: {
          shadowBlur: 20,
          shadowColor: 'rgba(99, 102, 241, 0.8)',
          shadowOffsetX: 0,
          shadowOffsetY: 0
        }
      },
      // 其他词云变暗模糊的样式
      blur: {
        itemStyle: {
          opacity: 0.15
        },
        textStyle: {
          shadowBlur: 8,
          shadowColor: 'rgba(0, 0, 0, 0.3)',
          opacity: 0.15
        }
      },
      data: data.map(d => ({
        name: d.name,
        value: d.count
      })).sort((a, b) => b.value - a.value)
    }]
  }
}

/** 横向柱状图 */
function buildHorizontalBar(data, topN = 10) {
  const list = data.slice(0, topN).reverse()
  return {
    animation: true,
    animationDuration: 800,
    animationEasing: 'cubicInOut',
    animationDurationUpdate: 600,
    animationEasingUpdate: 'cubicInOut',
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '8%', bottom: '3%', top: '3%', containLabel: true },
    xAxis: {
      type: 'value',
      axisLabel: { color: '#94a3b8', fontSize: 10 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }
    },
    yAxis: {
      type: 'category',
      data: list.map(d => d.name),
      axisLabel: { color: '#94a3b8', fontSize: 11 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    series: [{
      type: 'bar',
      data: list.map(d => d.count),
      animationDelay: function (idx) { return idx * 50 },
      itemStyle: {
        borderRadius: [0, 4, 4, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
          { offset: 0, color: '#8b5cf6' },
          { offset: 1, color: '#6366f1' }
        ])
      }
    }]
  }
}

/** 饼图（玫瑰图） */
function buildRoseChart(data) {
  return {
    animation: true,
    animationDuration: 800,
    animationEasing: 'cubicInOut',
    animationType: 'scale',
    animationTypeUpdate: 'expansion',
    tooltip: { trigger: 'item', formatter: '{b}: {c} 套 ({d}%)' },
    legend: {
      bottom: 0,
      textStyle: { color: '#94a3b8', fontSize: 10 }
    },
    series: [{
      type: 'pie',
      radius: ['25%', '65%'],
      center: ['50%', '45%'],
      roseType: 'area',
      animationDuration: 1000,
      animationEasing: 'cubicInOut',
      itemStyle: { borderRadius: 4, borderColor: 'transparent', borderWidth: 2 },
      label: { fontSize: 10, color: '#94a3b8' },
      data: data.slice(0, 8).map(d => ({
        name: d.name,
        value: d.count
      }))
    }]
  }
}

// ============ 渲染所有图表 ============
function renderAllCharts() {
  // 防止重复渲染
  if (chartsRendered) {
    // 已经渲染过，只需 resize
    handleResize()
    return
  }

  const data = rawDataCache.value
  if (!data) return

  const {
    districtRes, elevatorRes, priceRes, areaRes,
    decorationRes, yearRes, roomTypeRes, orientationRes, floorRes
  } = data

  // 依次渲染各图表
  if (districtRes?.code === 200) initChart('district', buildDistrictChart(districtRes.data))
  if (elevatorRes?.code === 200) initChart('elevator', buildElevatorChart(elevatorRes.data))
  if (priceRes?.code === 200) initChart('price', buildRangeChart(priceRes.data, 'price'))
  if (areaRes?.code === 200) initChart('area', buildRangeChart(areaRes.data, 'area'))
  if (districtRes?.code === 200) initChart('wordcloud', buildWordCloud(districtRes.data))
  if (roomTypeRes?.code === 200) initChart('roomType', buildHorizontalBar(roomTypeRes.data))
  if (decorationRes?.code === 200) initChart('decoration', buildRoseChart(decorationRes.data))
  if (orientationRes?.code === 200) initChart('orientation', buildRoseChart(orientationRes.data))
  if (yearRes?.code === 200) initChart('year', buildRangeChart(yearRes.data, 'year'))
  if (floorRes?.code === 200) initChart('floor', buildRangeChart(floorRes.data, 'floor'))

  chartsRendered = true
  dynamicChartsRendered = false
  renderDynamicCharts()
}

// ============ 加载所有数据（不渲染图表，只存储数据） ============
async function loadAllData() {
  loading.value = true
  // 所有请求在 loading=false 之前全部完成，确保 renderAllCharts 时数据已就绪
  let dynamicChartsData = []
  try {
    const [
      summaryRes, districtRes, elevatorRes,
      priceRes, areaRes, decorationRes,
      yearRes, roomTypeRes, orientationRes, floorRes,
      chartConfigsRes
    ] = await Promise.all([
      getSummary(), getDistrict(), getElevator(),
      getPriceRange(), getAreaRange(), getDecoration(),
      getYear(), getRoomType(), getOrientation(), getFloor(),
      getPublicChartConfigs()
    ])

    if (summaryRes.code === 200) summaryData.value = summaryRes.data

    rawDataCache.value = {
      districtRes, elevatorRes, priceRes, areaRes,
      decorationRes, yearRes, roomTypeRes, orientationRes, floorRes
    }

    // 加载动态图表数据（也在 loading 期间完成）
    if (chartConfigsRes?.code === 200) {
      const allCharts = chartConfigsRes.data || []

      // 用 (x_field, chart_type) 配对识别内置图表，同步标题
      const matchedKeys = new Set()
      const newTitles = { ...builtinTitles.value }
      for (const pattern of BUILTIN_PATTERNS) {
        const matched = allCharts.find(
          c => c.x_field === pattern.x_field && c.chart_type === pattern.chart_type
        )
        if (matched) {
          newTitles[pattern.key] = matched.title
          matchedKeys.add(pattern.key)
        } else {
          newTitles[pattern.key] = pattern.defaultTitle
        }
      }
      builtinTitles.value = newTitles

      // 新图表 = 不在任何内置配对中的
      const newCharts = allCharts.filter(c => {
        return !BUILTIN_PATTERNS.some(
          p => c.x_field === p.x_field && c.chart_type === p.chart_type
        )
      })

      const genPromises = newCharts.map(async (chart) => {
        try {
          const genRes = await generateChartDataPublic({
            x_field: chart.x_field,
            y_field: chart.y_field,
            chart_type: chart.chart_type || 'bar'
          })
          if (genRes.code === 200) {
            return { ...chart, generated: genRes.data }
          }
          return null
        } catch (e) {
          console.error('动态图表数据加载失败:', chart.title, e)
          return null
        }
      })
      const results = await Promise.all(genPromises)
      dynamicChartsData = results.filter(Boolean)
    }
  } catch (err) {
    console.error('数据加载失败:', err)
  } finally {
    dynamicCharts.value = dynamicChartsData
    loading.value = false
  }
}

function renderDynamicCharts() {
  if (dynamicChartsRendered) return
  const charts = dynamicCharts.value
  if (!charts || charts.length === 0) return

  const ec = window.echarts
  if (!ec) return

  charts.forEach(chart => {
    const dom = dynamicChartRefs[chart.id]
    if (!dom) return

    if (dynamicChartInstances[chart.id]) {
      dynamicChartInstances[chart.id].dispose()
    }

    const instance = ec.init(dom)
    dynamicChartInstances[chart.id] = instance

    const gen = chart.generated
    const categories = gen?.categories || []
    const values = gen?.values || []
    const chartType = chart.chart_type || 'bar'

    let option = {}
    switch (chartType) {
      case 'pie':
        option = {
          tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
          legend: { bottom: 0, textStyle: { color: '#94a3b8', fontSize: 11 } },
          series: [{
            type: 'pie', radius: ['40%', '68%'], center: ['50%', '46%'],
            itemStyle: { borderRadius: 6, borderColor: 'transparent', borderWidth: 3 },
            label: { color: '#94a3b8', fontSize: 10, formatter: '{b}\n{d}%' },
            data: categories.slice(0, 12).map((c, i) => ({ name: c, value: values[i] }))
          }]
        }
        break
      case 'rose':
        option = {
          tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
          legend: { bottom: 0, textStyle: { color: '#94a3b8', fontSize: 10 } },
          series: [{
            type: 'pie', radius: ['20%', '62%'], center: ['50%', '46%'],
            roseType: 'area',
            itemStyle: { borderRadius: 4, borderColor: 'transparent', borderWidth: 2 },
            label: { fontSize: 10, color: '#94a3b8' },
            data: categories.slice(0, 15).map((c, i) => ({ name: c, value: values[i] }))
          }]
        }
        break
      case 'line':
        option = {
          tooltip: { trigger: 'axis' },
          grid: { left: '3%', right: '8%', bottom: '8%', top: '5%', containLabel: true },
          xAxis: { type: 'category', data: categories, axisLabel: { color: '#94a3b8', fontSize: 10, rotate: categories.length > 8 ? 25 : 0 }, axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } } },
          yAxis: { type: 'value', axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } } },
          series: [{ type: 'line', data: values, smooth: true, lineStyle: { color: '#a78bfa', width: 2 }, itemStyle: { color: '#c4b5fd' }, areaStyle: { color: new ec.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(167,139,250,0.3)' }, { offset: 1, color: 'rgba(167,139,250,0.02)' }]) } }]
        }
        break
      case 'wordcloud':
        option = {
          tooltip: { show: true, formatter: '{b}: {c}' },
          series: [{
            type: 'wordCloud', shape: 'circle',
            left: 'center', top: 'center', width: '90%', height: '90%',
            sizeRange: [14, 55], rotationRange: [-45, 45], rotationStep: 45,
            gridSize: 8, drawOutOfBound: false,
            textStyle: { fontFamily: 'Noto Sans SC, sans-serif', fontWeight: 'bold', color: () => ['#8b5cf6','#a78bfa','#7c3aed','#6366f1','#818cf8','#c084fc','#e879f9'][Math.floor(Math.random() * 7)] },
            emphasis: { focus: 'self', scale: 1.25, textStyle: { shadowBlur: 16, shadowColor: 'rgba(99,102,241,0.7)' } },
            data: categories.map((c, i) => ({ name: c, value: values[i] })).sort((a, b) => b.value - a.value)
          }]
        }
        break
      default:
        option = {
          tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
          grid: { left: '3%', right: '8%', bottom: '8%', top: '5%', containLabel: true },
          xAxis: { type: 'category', data: categories, axisLabel: { color: '#94a3b8', fontSize: 10, rotate: categories.length > 8 ? 25 : 0 }, axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } } },
          yAxis: { type: 'value', axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } } },
          series: [{ type: 'bar', data: values, animationDelay: (idx) => idx * 40, itemStyle: { borderRadius: [4, 4, 0, 0], color: new ec.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#a78bfa' }, { offset: 1, color: '#7c3aed' }]) } }]
        }
        break
    }
    instance.setOption(option, true)
  })

  dynamicChartsRendered = true
}

// ============ 监听 loading 状态，DOM 渲染完成后初始化图表 ============
watch(loading, async (newVal) => {
  if (!newVal && rawDataCache.value) {
    await nextTick()
    setTimeout(() => {
      renderAllCharts()
    }, 100)
  }
})

// ============ 窗口大小变化时重绘图表 ============
function handleResize() {
  Object.values(chartInstances).forEach(inst => {
    if (inst && typeof inst.resize === 'function') inst.resize()
  })
  Object.values(dynamicChartInstances).forEach(inst => {
    if (inst && typeof inst.resize === 'function') inst.resize()
  })
}

// ============ 生命周期 ============
onMounted(() => {
  updateTime()
  timeTimer = setInterval(updateTime, 1000)
  loadAllData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (timeTimer) clearInterval(timeTimer)
  window.removeEventListener('resize', handleResize)
  Object.values(chartInstances).forEach(inst => {
    if (inst) inst.dispose()
  })
  Object.values(dynamicChartInstances).forEach(inst => {
    if (inst) inst.dispose()
  })
})
</script>

<style scoped>
/* ============ 容器 ============ */
.dashboard {
  min-height: 100vh;
  background:
    radial-gradient(ellipse at 20% 0%, rgba(124, 58, 237, 0.1) 0%, transparent 50%),
    radial-gradient(ellipse at 80% 100%, rgba(99, 102, 241, 0.08) 0%, transparent 50%),
    linear-gradient(135deg, #0c0a3e 0%, #1e1b4b 25%, #312e81 50%, #4c1d95 75%, #5b21b6 100%);
  padding-bottom: 40px;
}

/* ============ 顶部导航栏 ============ */
.dashboard-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 28px;
  background: rgba(12, 10, 62, 0.85);
  border-bottom: 1px solid rgba(139, 92, 246, 0.2);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-logo svg { display: block; }

.header-title h1 {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: 2px;
}

.header-title span {
  font-size: 11px;
  color: var(--text-muted);
  letter-spacing: 1px;
}

.header-center {
  display: flex;
  align-items: center;
}

.live-badge {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 16px;
  background: rgba(16, 185, 129, 0.1);
  border: 1px solid rgba(16, 185, 129, 0.25);
  border-radius: 20px;
  font-size: 13px;
  color: #34d399;
}

.live-dot {
  width: 8px;
  height: 8px;
  background: #10b981;
  border-radius: 50%;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.4; transform: scale(1.3); }
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-name {
  font-size: 14px;
  color: var(--text-secondary);
}

.export-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: rgba(139, 92, 246, 0.1);
  border: 1px solid rgba(139, 92, 246, 0.25);
  border-radius: var(--radius-sm);
  color: #c4b5fd;
  font-size: 13px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.25s ease;
  white-space: nowrap;
}

.export-btn:hover:not(:disabled) {
  background: rgba(139, 92, 246, 0.2);
  border-color: rgba(139, 92, 246, 0.4);
}

.export-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.logout-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.25);
  border-radius: var(--radius-sm);
  color: #fca5a5;
  font-size: 13px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.25s ease;
}

.logout-btn:hover {
  background: rgba(239, 68, 68, 0.2);
  border-color: rgba(239, 68, 68, 0.4);
}

/* AI 助手按钮 */
.ai-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.15), rgba(99, 102, 241, 0.1));
  border: 1px solid rgba(139, 92, 246, 0.3);
  border-radius: var(--radius-sm);
  color: #c4b5fd;
  font-size: 13px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
  position: relative;
  overflow: hidden;
}

.ai-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.05), transparent);
  transition: left 0.5s ease;
}

.ai-btn:hover::before {
  left: 100%;
}

.ai-btn:hover {
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.3), rgba(99, 102, 241, 0.2));
  border-color: rgba(167, 139, 250, 0.5);
  box-shadow: 0 0 20px rgba(139, 92, 246, 0.3);
  transform: translateY(-1px);
}

.ai-btn:active {
  transform: translateY(0);
}

/* ============ 主内容区域 ============ */
.dashboard-content {
  max-width: 1600px;
  margin: 0 auto;
  padding: 20px 24px;
}

/* ============ 行布局 ============ */
.row {
  display: flex;
  gap: 18px;
  margin-bottom: 18px;
}

.summary-row { margin-bottom: 20px; }

.two-col .col-7 { flex: 7; }
.two-col .col-5 { flex: 5; }
.two-col .col-6 { flex: 6; }
.single-col .col-12 { flex: 12; }
.three-col .col-4 { flex: 4; }

/* ============ 图表卡片 ============ */
.chart-card {
  padding: 18px 20px;
  overflow: hidden;
}

.chart-header {
  margin-bottom: 8px;
}

.chart-header h3 {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: 1px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.chart-header h3::before {
  content: '';
  display: inline-block;
  width: 3px;
  height: 16px;
  background: linear-gradient(180deg, #a78bfa, #6366f1);
  border-radius: 2px;
}

.chart-body {
  width: 100%;
  height: 300px;
}

.chart-body-lg {
  height: 350px;
}

/* ============ 加载屏幕 ============ */
.loading-screen {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 80vh;
  gap: 20px;
}

.loading-spinner {
  width: 48px;
  height: 48px;
  border: 3px solid rgba(139, 92, 246, 0.2);
  border-top-color: #a78bfa;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-screen p {
  color: var(--text-muted);
  font-size: 14px;
}

/* ============ 响应式 ============ */
@media (max-width: 1200px) {
  .row { flex-wrap: wrap; }
  .col-7, .col-5, .col-6, .col-4, .col-12 { flex: 1 1 100% !important; }
  .chart-body { height: 260px; }
  .chart-body-lg { height: 300px; }
}
</style>
