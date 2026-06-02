<!--
  ChartManagement.vue —— 可视化图表管理页面
  提供图表的增删改查、智能生成、搜索过滤功能
-->
<template>
  <div class="chart-management">
    <!-- 顶部操作栏 -->
    <div class="top-bar">
      <button class="add-btn" @click="showAddModal = true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
          <line x1="12" y1="5" x2="12" y2="19"/>
          <line x1="5" y1="12" x2="19" y2="12"/>
        </svg>
        新增图表
      </button>

      <div class="search-box">
        <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
          <circle cx="11" cy="11" r="8"/>
          <line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
        <input
          v-model="searchKeyword"
          type="text"
          class="search-input"
          placeholder="搜索图表数据，如输入「海淀」查看对应区域数据..."
          @keyup.enter="handleSearch"
        />
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>加载中...</p>
    </div>

    <!-- 图表列表 -->
    <div v-else-if="!searchResults.length && !searched" class="chart-grid">
      <div v-if="charts.length === 0" class="empty-state">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="64" height="64">
          <rect x="3" y="3" width="18" height="18" rx="2"/>
          <line x1="3" y1="9" x2="21" y2="9"/>
          <line x1="9" y1="21" x2="9" y2="9"/>
        </svg>
        <p>暂无图表配置</p>
        <p class="empty-hint">点击"新增图表"创建你的第一个图表</p>
      </div>

      <div
        v-for="chart in charts"
        :key="chart.id"
        class="chart-card"
        @click="openChartPreview(chart)"
      >
        <div class="card-header">
          <h3 class="card-title">{{ chart.title }}</h3>
          <div class="card-actions">
            <button class="action-btn edit-btn" @click.stop="openEditModal(chart)" title="编辑">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
                <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
              </svg>
            </button>
            <button class="action-btn delete-btn" @click.stop="handleDelete(chart)" title="删除">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
                <polyline points="3,6 5,6 21,6"/>
                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
              </svg>
            </button>
          </div>
        </div>
        <div class="card-meta">
          <span class="meta-tag">{{ chartTypeLabel(chart.chart_type) }}</span>
          <span class="meta-field">X: {{ fieldLabel(chart.x_field) }}</span>
          <span class="meta-field">Y: {{ fieldLabel(chart.y_field) }}</span>
        </div>
        <div class="card-desc" v-if="chart.description">{{ chart.description }}</div>
        <div class="card-time">{{ formatTime(chart.updated_at || chart.created_at) }}</div>
      </div>
    </div>

    <!-- 搜索结果 -->
    <div v-else class="search-results">
      <div class="results-header">
        <h3>搜索结果：{{ searchKeyword }}</h3>
        <button class="clear-search-btn" @click="clearSearch">清除搜索</button>
      </div>
      <div v-if="searchResults.length === 0" class="empty-state">
        <p>未找到匹配的数据</p>
      </div>
      <div v-for="result in searchResults" :key="result.chart_id" class="result-card">
        <div class="result-title">{{ result.title }}</div>
        <div class="result-meta">
          {{ chartTypeLabel(result.chart_type) }} | X: {{ fieldLabel(result.x_field) }}
        </div>
        <div class="result-chart" :data-cid="result.chart_id"></div>
      </div>
    </div>

    <!-- ==================== 新增/编辑图表弹窗 ==================== -->
    <div class="modal-overlay" v-if="showAddModal || showEditModal" @click.self="closeModal">
      <div class="modal-card large-modal">
        <h2 class="modal-title">{{ showEditModal ? '编辑图表' : '新增图表' }}</h2>

        <!-- 第一步：配置图表参数 -->
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">图表标题</label>
            <input v-model="form.title" type="text" class="form-input" placeholder="如：各市区房源分布" />
          </div>
          <div class="form-group">
            <label class="form-label">图表类型</label>
            <select v-model="form.chart_type" class="form-input form-select" @change="onFieldChange">
              <option value="">请选择图表类型</option>
              <option v-for="ct in chartTypes" :key="ct.value" :value="ct.value">{{ ct.label }}</option>
            </select>
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label class="form-label">X 轴字段</label>
            <select v-model="form.x_field" class="form-input form-select" @change="onFieldChange">
              <option value="">请选择 X 轴字段</option>
              <option v-for="f in availableFields" :key="f.value" :value="f.value">{{ f.label }}</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Y 轴字段</label>
            <select v-model="form.y_field" class="form-input form-select" @change="onFieldChange">
              <option value="">请选择 Y 轴字段</option>
              <option v-for="f in availableFields" :key="f.value" :value="f.value">{{ f.label }}</option>
            </select>
          </div>
        </div>

        <div class="form-group">
          <label class="form-label">描述（可选）</label>
          <textarea v-model="form.description" class="form-input form-textarea" placeholder="图表描述..." rows="2"></textarea>
        </div>

        <!-- 生成预览按钮 -->
        <div class="form-actions" v-if="showAddModal">
          <button class="generate-btn" @click="handleGenerate" :disabled="generating">
            <span v-if="generating" class="btn-spinner"></span>
            <span v-else>智能生成预览数据</span>
          </button>
        </div>

        <!-- 生成结果预览 -->
        <div v-if="previewData" class="preview-section">
          <h4>数据预览</h4>
          <div class="preview-table-wrapper">
            <table class="preview-table">
              <thead>
                <tr>
                  <th>{{ fieldLabel(form.x_field) }}</th>
                  <th>{{ fieldLabel(form.y_field) }}</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(cat, idx) in previewData.categories.slice(0, 10)" :key="cat">
                  <td>{{ cat }}</td>
                  <td>{{ previewData.values[idx] }}</td>
                </tr>
              </tbody>
            </table>
            <p v-if="previewData.categories.length > 10" class="preview-hint">
              ...共 {{ previewData.categories.length }} 条数据
            </p>
          </div>
        </div>

        <!-- 底部按钮 -->
        <div class="modal-footer">
          <button class="modal-btn cancel-btn" @click="closeModal">取消</button>
          <button class="modal-btn confirm-btn" @click="handleSave" :disabled="saving">
            <span v-if="saving" class="btn-spinner"></span>
            <span v-else>{{ showEditModal ? '保存修改' : '保存图表' }}</span>
          </button>
        </div>
      </div>
    </div>
    <!-- ==================== 图表预览弹窗 ==================== -->
    <div class="modal-overlay" v-if="showPreviewModal" @click.self="closeChartPreview">
      <div class="modal-card preview-modal">
        <div class="preview-header">
          <h2 class="modal-title">{{ previewChartData?.title }}</h2>
          <button class="close-btn" @click="closeChartPreview">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="20" height="20">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>

        <!-- 图表容器 -->
        <div class="preview-chart-wrapper">
          <div v-if="previewLoading" class="loading-small">
            <div class="spinner"></div>
            <p>正在加载图表数据...</p>
          </div>
          <div v-else ref="chartPreviewRef" class="preview-chart-body"></div>
        </div>

        <!-- 图表信息 -->
        <div class="preview-info">
          <div class="preview-meta">
            <span class="meta-tag">{{ chartTypeLabel(previewChartData?.chart_type) }}</span>
            <span class="meta-field">X 轴：{{ fieldLabel(previewChartData?.x_field) }}</span>
            <span class="meta-field">Y 轴：{{ fieldLabel(previewChartData?.y_field) }}</span>
          </div>
          <p class="preview-desc" v-if="previewChartData?.description">{{ previewChartData.description }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import {
  getChartConfigs,
  createChartConfig,
  updateChartConfig,
  deleteChartConfig,
  getChartFields,
  generateChartData,
  searchChartData,
  getDistrict,
  getElevator,
  getPriceRange,
  getAreaRange,
  getDecoration,
  getYear,
  getRoomType,
  getOrientation,
  getFloor
} from '../api/index.js'

const charts = ref([])
const loading = ref(true)

const availableFields = ref([])
const chartTypes = ref([])

const form = ref({
  title: '',
  chart_type: '',
  x_field: '',
  y_field: '',
  description: ''
})

const showAddModal = ref(false)
const showEditModal = ref(false)
const editingId = ref(null)
const previewData = ref(null)
const generating = ref(false)
const saving = ref(false)

const searchKeyword = ref('')
const searchResults = ref([])
const searched = ref(false)

const showPreviewModal = ref(false)
const previewChartData = ref(null)
const previewLoading = ref(false)
const chartPreviewRef = ref(null)
let previewInstance = null

function fieldLabel(value) {
  const f = availableFields.value.find(v => v.value === value)
  return f ? f.label : value
}

function chartTypeLabel(value) {
  const t = chartTypes.value.find(v => v.value === value)
  return t ? t.label : value
}

function formatTime(t) {
  if (!t) return ''
  return t.replace('T', ' ').substring(0, 19)
}

async function loadCharts() {
  loading.value = true
  try {
    const res = await getChartConfigs()
    if (res.code === 200) {
      charts.value = res.data || []
    }
  } catch (e) {
    console.error('加载图表列表失败', e)
  } finally {
    loading.value = false
  }
}

async function loadFields() {
  try {
    const res = await getChartFields()
    if (res.code === 200) {
      availableFields.value = res.data.fields || []
      chartTypes.value = res.data.chart_types || []
    }
  } catch (e) {
    console.error('加载字段列表失败', e)
  }
}

function onFieldChange() {
  previewData.value = null
}

async function handleGenerate() {
  if (!form.value.x_field || !form.value.y_field) {
    alert('请先选择 X 轴和 Y 轴字段')
    return
  }
  generating.value = true
  try {
    const res = await generateChartData({
      x_field: form.value.x_field,
      y_field: form.value.y_field,
      chart_type: form.value.chart_type || 'bar'
    })
    if (res.code === 200) {
      previewData.value = res.data
    }
  } catch (e) {
    console.error('生成数据失败', e)
    alert('生成数据失败，请重试')
  } finally {
    generating.value = false
  }
}

async function handleSave() {
  if (!form.value.title) {
    alert('请输入图表标题')
    return
  }
  if (!form.value.chart_type) {
    alert('请选择图表类型')
    return
  }
  if (!form.value.x_field || !form.value.y_field) {
    alert('请选择 X 轴和 Y 轴字段')
    return
  }

  saving.value = true
  try {
    if (showEditModal.value) {
      const res = await updateChartConfig(editingId.value, {
        title: form.value.title,
        chart_type: form.value.chart_type,
        x_field: form.value.x_field,
        y_field: form.value.y_field,
        description: form.value.description || undefined
      })
      if (res.code === 200) {
        closeModal()
        await loadCharts()
      }
    } else {
      const res = await createChartConfig({
        title: form.value.title,
        chart_type: form.value.chart_type,
        x_field: form.value.x_field,
        y_field: form.value.y_field,
        description: form.value.description || undefined
      })
      if (res.code === 200) {
        closeModal()
        await loadCharts()
      }
    }
  } catch (e) {
    console.error('保存失败', e)
    alert('保存失败，请重试')
  } finally {
    saving.value = false
  }
}

function openEditModal(chart) {
  editingId.value = chart.id
  form.value = {
    title: chart.title,
    chart_type: chart.chart_type,
    x_field: chart.x_field,
    y_field: chart.y_field,
    description: chart.description || ''
  }
  previewData.value = null
  showEditModal.value = true
}

function closeModal() {
  showAddModal.value = false
  showEditModal.value = false
  editingId.value = null
  form.value = {
    title: '',
    chart_type: '',
    x_field: '',
    y_field: '',
    description: ''
  }
  previewData.value = null
}

async function handleDelete(chart) {
  if (!confirm(`确定要删除图表"${chart.title}"吗？`)) return
  try {
    const res = await deleteChartConfig(chart.id)
    if (res.code === 200) {
      await loadCharts()
    }
  } catch (e) {
    console.error('删除失败', e)
    alert('删除失败，请重试')
  }
}

async function handleSearch() {
  if (!searchKeyword.value.trim()) return
  searched.value = true
  loading.value = true
  try {
    const res = await searchChartData(searchKeyword.value.trim())
    if (res.code === 200) {
      searchResults.value = res.data || []
    }
  } catch (e) {
    console.error('搜索失败', e)
  } finally {
    loading.value = false
    await nextTick()
    renderSearchCharts()
  }
}

function clearSearch() {
  disposeSearchCharts()
  searchKeyword.value = ''
  searchResults.value = []
  searched.value = false
}

const searchChartMap = {}

function disposeSearchCharts() {
  Object.values(searchChartMap).forEach(inst => {
    if (inst) inst.dispose()
  })
  Object.keys(searchChartMap).forEach(k => delete searchChartMap[k])
}

function renderSearchCharts() {
  disposeSearchCharts()

  const ec = window.echarts
  if (!ec) return

  searchResults.value.forEach(result => {
    const dom = document.querySelector(`.result-chart[data-cid="${result.chart_id}"]`)
    if (!dom) return

    const instance = ec.init(dom)
    searchChartMap[result.chart_id] = instance

    const categories = result.categories || []
    const values = result.values || []
    const matched = result.matched || []
    const chartType = result.chart_type || 'bar'

    let option = {}
    switch (chartType) {
      case 'pie':
        option = {
          tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
          legend: { bottom: 0, textStyle: { color: '#94a3b8', fontSize: 10 } },
          series: [{
            type: 'pie', radius: ['45%', '70%'], center: ['50%', '48%'],
            avoidLabelOverlap: false,
            itemStyle: { borderRadius: 6, borderColor: 'transparent', borderWidth: 3 },
            label: {
              color: '#94a3b8', fontSize: 10,
              formatter: function (p) {
                const idx = p.dataIndex
                return matched[idx] ? '{hl|' + p.name + '}' : p.name
              },
              rich: { hl: { fontWeight: 'bold', color: '#a78bfa', fontSize: 12 } }
            },
            data: categories.map((c, i) => ({
              name: c, value: values[i],
              itemStyle: matched[i] ? {
                color: new ec.graphic.LinearGradient(0, 0, 1, 1, [{ offset: 0, color: '#8b5cf6' }, { offset: 1, color: '#a78bfa' }])
              } : {
                color: 'rgba(139, 92, 246, 0.15)'
              }
            }))
          }]
        }
        break
      case 'rose':
        option = {
          tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
          legend: { bottom: 0, textStyle: { color: '#94a3b8', fontSize: 10 } },
          series: [{
            type: 'pie', radius: ['25%', '65%'], center: ['50%', '48%'],
            roseType: 'area',
            itemStyle: { borderRadius: 4, borderColor: 'transparent', borderWidth: 2 },
            label: { fontSize: 10, color: '#94a3b8' },
            data: categories.slice(0, 8).map((c, i) => ({
              name: c, value: values[i],
              itemStyle: matched[i] ? {} : { color: 'rgba(139, 92, 246, 0.12)' }
            }))
          }]
        }
        break
      case 'wordcloud':
        option = {
          tooltip: { show: true, formatter: '{b}: {c} 套' },
          series: [{
            type: 'wordCloud', shape: 'circle',
            left: 'center', top: 'center', width: '90%', height: '90%',
            sizeRange: [14, 50], rotationRange: [-45, 45], rotationStep: 45,
            gridSize: 8, drawOutOfBound: false, layoutAnimation: true,
            emphasis: { focus: 'self', scale: 1.25, textStyle: { shadowBlur: 16, shadowColor: 'rgba(99,102,241,0.7)' } },
            blur: { itemStyle: { opacity: 0.15 }, textStyle: { opacity: 0.15 } },
            data: categories.map((c, i) => ({
              name: c, value: values[i],
              textStyle: matched[i]
                ? { color: '#c4b5fd', fontWeight: 'bold' }
                : { color: '#3a3560', fontWeight: 'normal' }
            }))
          }]
        }
        break
      default:
        option = {
          tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
          grid: { left: '3%', right: '6%', bottom: '8%', top: '5%', containLabel: true },
          xAxis: {
            type: 'category', data: categories,
            axisLabel: {
              color: '#94a3b8', fontSize: 11,
              rotate: categories.length > 6 ? 25 : 0,
              formatter: function (value) { return value }
            },
            axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
          },
          yAxis: {
            type: 'value', axisLabel: { color: '#94a3b8' },
            splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }
          },
          series: [{
            type: 'bar', data: values.map(function (v, i) {
              return {
                value: v,
                itemStyle: matched[i]
                  ? {
                      borderRadius: [4, 4, 0, 0],
                      color: new ec.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#a78bfa' }, { offset: 1, color: '#7c3aed' }])
                    }
                  : {
                      borderRadius: [4, 4, 0, 0],
                      color: 'rgba(139, 92, 246, 0.15)'
                    }
              }
            }),
            animationDelay: (idx) => idx * 40
          }]
        }
        break
    }
    instance.setOption(option, true)
  })
}

/** 图表配置 -> stats API 映射表 */
const chartApiMap = {
  district_bar:      { fn: getDistrict,   builder: 'districtBar' },
  district_wordcloud:{ fn: getDistrict,   builder: 'wordcloud' },
  elevator_pie:      { fn: getElevator,   builder: 'elevatorPie' },
  elevator_bar:      { fn: getElevator,   builder: 'elevatorPie' },
  elevator_rose:     { fn: getElevator,   builder: 'elevatorPie' },
  price_bar:         { fn: getPriceRange, builder: 'range' },
  price_line:        { fn: getPriceRange, builder: 'range' },
  area_bar:          { fn: getAreaRange,  builder: 'range' },
  area_line:         { fn: getAreaRange,  builder: 'range' },
  decoration_rose:   { fn: getDecoration, builder: 'rose' },
  decoration_pie:    { fn: getDecoration, builder: 'rose' },
  decoration_bar:    { fn: getDecoration, builder: 'rose' },
  orientation_rose:  { fn: getOrientation,builder: 'rose' },
  orientation_pie:   { fn: getOrientation,builder: 'rose' },
  orientation_bar:   { fn: getOrientation,builder: 'rose' },
  year_bar:          { fn: getYear,       builder: 'range' },
  year_line:         { fn: getYear,       builder: 'range' },
  floor_bar:         { fn: getFloor,      builder: 'range' },
  floor_line:        { fn: getFloor,      builder: 'range' },
  room_type_bar:     { fn: getRoomType,   builder: 'horizontalBar' },
  room_type_pie:     { fn: getRoomType,   builder: 'horizontalBar' },
}

function getChartApi(chart) {
  const key = `${chart.x_field}_${chart.chart_type}`
  return chartApiMap[key] || null
}

async function openChartPreview(chart) {
  showPreviewModal.value = true
  previewChartData.value = chart
  previewLoading.value = true

  const mapped = getChartApi(chart)
  if (mapped) {
    try {
      const res = await mapped.fn()
      if (res.code === 200) {
        previewChartData.value = { ...chart, apiData: res.data, builder: mapped.builder }
      }
    } catch (e) {
      console.error('加载图表数据失败', e)
    }
  } else {
    try {
      const res = await generateChartData({
        x_field: chart.x_field,
        y_field: chart.y_field,
        chart_type: chart.chart_type
      })
      if (res.code === 200) {
        previewChartData.value = { ...chart, apiData: res.data, builder: 'generic' }
      }
    } catch (e) {
      console.error('加载图表数据失败', e)
    }
  }

  previewLoading.value = false
  await nextTick()
  renderChartPreview()
}

function closeChartPreview() {
  showPreviewModal.value = false
  previewChartData.value = null
  if (previewInstance) {
    previewInstance.dispose()
    previewInstance = null
  }
}

function renderChartPreview() {
  const dom = chartPreviewRef.value
  if (!dom) return
  if (previewInstance) {
    previewInstance.dispose()
    previewInstance = null
  }

  const ec = window.echarts
  if (!ec) return

  const chart = previewChartData.value
  const data = chart?.apiData
  const builder = chart?.builder
  if (!data || !builder) return

  const instance = ec.init(dom)
  previewInstance = instance

  let option = {}
  switch (builder) {
    case 'districtBar':
      option = buildDistrictBar(ec, data)
      break
    case 'wordcloud':
      option = buildWordCloud(data)
      break
    case 'elevatorPie':
      option = buildElevatorPie(ec, data)
      break
    case 'range':
      option = buildRangeBar(ec, data)
      break
    case 'rose':
      option = buildRose(ec, data)
      break
    case 'horizontalBar':
      option = buildHorizontalBar(ec, data)
      break
    case 'generic':
      option = buildGenericChart(ec, chart)
      break
    default:
      option = buildFallback(ec, chart)
      break
  }

  instance.setOption(option, true)
}

/** 市区柱状图 —— 与 Dashboard 一致 */
function buildDistrictBar(ec, data) {
  const names = data.map(d => d.name)
  const counts = data.map(d => d.count)
  return {
    animation: true, animationDuration: 800, animationEasing: 'cubicInOut',
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '8%', bottom: '8%', top: '5%', containLabel: true },
    xAxis: {
      type: 'category', data: names,
      axisLabel: { color: '#94a3b8', fontSize: 11, rotate: 30 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    yAxis: {
      type: 'value', name: '房源数',
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }
    },
    series: [{
      type: 'bar', data: counts,
      animationDelay: function (idx) { return idx * 50 },
      itemStyle: {
        borderRadius: [4, 4, 0, 0],
        color: new ec.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#a78bfa' }, { offset: 1, color: '#7c3aed' }
        ])
      },
      emphasis: { itemStyle: { color: '#c4b5fd' } }
    }]
  }
}

/** 区间柱状图 —— 与 Dashboard 一致 */
function buildRangeBar(ec, data) {
  const dist = data.distribution || []
  return {
    animation: true, animationDuration: 800, animationEasing: 'cubicInOut',
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '6%', bottom: '5%', top: '5%', containLabel: true },
    xAxis: {
      type: 'category', data: dist.map(d => d.label),
      axisLabel: { color: '#94a3b8', fontSize: 10, rotate: dist.length > 6 ? 25 : 0 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    yAxis: {
      type: 'value', name: '房源数',
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }
    },
    series: [{
      type: 'bar', data: dist.map(d => d.count),
      animationDelay: function (idx) { return idx * 50 },
      itemStyle: {
        borderRadius: [4, 4, 0, 0],
        color: new ec.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#6366f1' }, { offset: 1, color: '#4f46e5' }
        ])
      }
    }]
  }
}

/** 词云图 —— 与 Dashboard 一致 */
function buildWordCloud(data) {
  return {
    tooltip: { show: true, formatter: '{b}: {c} 套' },
    series: [{
      type: 'wordCloud', shape: 'circle',
      left: 'center', top: 'center', width: '90%', height: '90%',
      sizeRange: [16, 60], rotationRange: [-45, 45], rotationStep: 45,
      gridSize: 8, drawOutOfBound: false, layoutAnimation: true,
      textStyle: {
        fontFamily: 'Noto Sans SC, sans-serif', fontWeight: 'bold',
        color: function () {
          const colors = ['#8b5cf6','#a78bfa','#7c3aed','#6366f1','#818cf8','#4f46e5','#c084fc','#e879f9','#c4b5fd','#6d28d9','#5b21b6','#4338ca','#a855f7','#d8b4fe','#ddd6fe']
          return colors[Math.floor(Math.random() * colors.length)]
        }
      },
      emphasis: { focus: 'self', scale: 1.3, textStyle: { shadowBlur: 20, shadowColor: 'rgba(99,102,241,0.8)' } },
      blur: { itemStyle: { opacity: 0.15 }, textStyle: { shadowBlur: 8, shadowColor: 'rgba(0,0,0,0.3)', opacity: 0.15 } },
      data: data.map(d => ({ name: d.name, value: d.count })).sort((a, b) => b.value - a.value)
    }]
  }
}

/** 电梯饼图 —— 与 Dashboard 一致 */
function buildElevatorPie(ec, data) {
  const list = data.distribution || []
  return {
    animation: true, animationDuration: 800, animationEasing: 'cubicInOut',
    animationType: 'scale', animationTypeUpdate: 'expansion',
    tooltip: { trigger: 'item', formatter: '{b}: {c} 套 ({d}%)' },
    legend: { bottom: 0, textStyle: { color: '#94a3b8' } },
    series: [{
      type: 'pie', radius: ['45%', '70%'], center: ['50%', '45%'],
      avoidLabelOverlap: false,
      animationDuration: 1000, animationEasing: 'cubicInOut',
      itemStyle: { borderRadius: 6, borderColor: 'transparent', borderWidth: 3 },
      label: { show: true, color: '#94a3b8', formatter: '{b}\n{d}%' },
      emphasis: { label: { fontSize: 16, fontWeight: 'bold' } },
      data: list.map(item => ({
        name: item.name, value: item.count,
        itemStyle: {
          color: item.name === '有电梯'
            ? new ec.graphic.LinearGradient(0, 0, 1, 1, [{ offset: 0, color: '#8b5cf6' }, { offset: 1, color: '#a78bfa' }])
            : new ec.graphic.LinearGradient(0, 0, 1, 1, [{ offset: 0, color: '#6366f1' }, { offset: 1, color: '#818cf8' }])
        }
      }))
    }]
  }
}

/** 横向柱状图 —— 与 Dashboard 一致 */
function buildHorizontalBar(ec, data) {
  const topN = 10
  const list = data.slice(0, topN).reverse()
  return {
    animation: true, animationDuration: 800, animationEasing: 'cubicInOut',
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '8%', bottom: '3%', top: '3%', containLabel: true },
    xAxis: {
      type: 'value',
      axisLabel: { color: '#94a3b8', fontSize: 10 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }
    },
    yAxis: {
      type: 'category', data: list.map(d => d.name),
      axisLabel: { color: '#94a3b8', fontSize: 11 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    series: [{
      type: 'bar', data: list.map(d => d.count),
      animationDelay: function (idx) { return idx * 50 },
      itemStyle: {
        borderRadius: [0, 4, 4, 0],
        color: new ec.graphic.LinearGradient(0, 0, 1, 0, [
          { offset: 0, color: '#8b5cf6' }, { offset: 1, color: '#6366f1' }
        ])
      }
    }]
  }
}

/** 玫瑰图 —— 与 Dashboard 一致 */
function buildRose(ec, data) {
  return {
    animation: true, animationDuration: 800, animationEasing: 'cubicInOut',
    animationType: 'scale', animationTypeUpdate: 'expansion',
    tooltip: { trigger: 'item', formatter: '{b}: {c} 套 ({d}%)' },
    legend: { bottom: 0, textStyle: { color: '#94a3b8', fontSize: 10 } },
    series: [{
      type: 'pie', radius: ['25%', '65%'], center: ['50%', '45%'],
      roseType: 'area',
      animationDuration: 1000, animationEasing: 'cubicInOut',
      itemStyle: { borderRadius: 4, borderColor: 'transparent', borderWidth: 2 },
      label: { fontSize: 10, color: '#94a3b8' },
      data: data.slice(0, 8).map(d => ({ name: d.name, value: d.count }))
    }]
  }
}

/** 兜底 */
function buildFallback(ec, chart) {
  const categories = chart?.categories || []
  const values = chart?.values || []
  return {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '6%', bottom: '8%', top: '5%', containLabel: true },
    xAxis: { type: 'category', data: categories, axisLabel: { color: '#94a3b8', fontSize: 11, rotate: categories.length > 8 ? 30 : 0 }, axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } } },
    yAxis: { type: 'value', axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } } },
    series: [{ type: 'bar', data: values, animationDelay: function (idx) { return idx * 30 }, itemStyle: { borderRadius: [4, 4, 0, 0], color: new ec.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#a78bfa' }, { offset: 1, color: '#7c3aed' }]) } }]
  }
}

/** 通用图表 —— 任意 x_field / y_field / chart_type 组合 */
function buildGenericChart(ec, chart) {
  const data = chart?.apiData
  const categories = data?.categories || []
  const values = data?.values || []
  const chartType = chart?.chart_type || 'bar'

  switch (chartType) {
    case 'pie':
      return {
        tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
        legend: { bottom: 0, textStyle: { color: '#94a3b8', fontSize: 10 } },
        series: [{
          type: 'pie', radius: ['40%', '68%'], center: ['50%', '46%'],
          itemStyle: { borderRadius: 6, borderColor: 'transparent', borderWidth: 3 },
          label: { color: '#94a3b8', fontSize: 10, formatter: '{b}\n{d}%' },
          data: categories.map((c, i) => ({ name: c, value: values[i] }))
        }]
      }
    case 'rose':
      return {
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
    case 'line':
      return {
        tooltip: { trigger: 'axis' },
        grid: { left: '3%', right: '8%', bottom: '8%', top: '5%', containLabel: true },
        xAxis: { type: 'category', data: categories, axisLabel: { color: '#94a3b8', fontSize: 10, rotate: categories.length > 8 ? 25 : 0 }, axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } } },
        yAxis: { type: 'value', axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } } },
        series: [{ type: 'line', data: values, smooth: true, lineStyle: { color: '#a78bfa', width: 2 }, itemStyle: { color: '#c4b5fd' }, areaStyle: { color: new ec.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(167,139,250,0.3)' }, { offset: 1, color: 'rgba(167,139,250,0.02)' }]) } }]
      }
    case 'area':
      return {
        tooltip: { trigger: 'axis' },
        grid: { left: '3%', right: '8%', bottom: '8%', top: '5%', containLabel: true },
        xAxis: { type: 'category', data: categories, axisLabel: { color: '#94a3b8', fontSize: 10, rotate: categories.length > 8 ? 25 : 0 }, axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } } },
        yAxis: { type: 'value', axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } } },
        series: [{ type: 'line', data: values, smooth: true, lineStyle: { width: 0 }, areaStyle: { color: new ec.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(139,92,246,0.6)' }, { offset: 1, color: 'rgba(99,102,241,0.05)' }]) }, itemStyle: { color: '#a78bfa' } }]
      }
    case 'scatter':
      return {
        tooltip: { trigger: 'item', formatter: '{a}<br/>{b}: {c}' },
        grid: { left: '3%', right: '8%', bottom: '8%', top: '5%', containLabel: true },
        xAxis: { type: 'category', data: categories, axisLabel: { color: '#94a3b8', fontSize: 10 }, axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } } },
        yAxis: { type: 'value', axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } } },
        series: [{ type: 'scatter', data: values, symbolSize: 12, itemStyle: { color: new ec.graphic.LinearGradient(0, 0, 1, 1, [{ offset: 0, color: '#8b5cf6' }, { offset: 1, color: '#a78bfa' }]) } }]
      }
    case 'radar':
      return {
        tooltip: { trigger: 'item' },
        radar: { center: ['50%', '48%'], radius: '62%', indicator: categories.map(c => ({ name: c, max: Math.max(...values) * 1.2 })), axisName: { color: '#94a3b8', fontSize: 10 } },
        series: [{ type: 'radar', data: [{ value: values, name: chart?.title || '数据', areaStyle: { color: 'rgba(139,92,246,0.25)' }, lineStyle: { color: '#a78bfa' }, itemStyle: { color: '#c4b5fd' } }] }]
      }
    case 'wordcloud':
      return {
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
    default:
      return {
        tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
        grid: { left: '3%', right: '8%', bottom: '8%', top: '5%', containLabel: true },
        xAxis: { type: 'category', data: categories, axisLabel: { color: '#94a3b8', fontSize: 10, rotate: categories.length > 8 ? 25 : 0 }, axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } } },
        yAxis: { type: 'value', axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } } },
        series: [{ type: 'bar', data: values, animationDelay: (idx) => idx * 40, itemStyle: { borderRadius: [4, 4, 0, 0], color: new ec.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#a78bfa' }, { offset: 1, color: '#7c3aed' }]) } }]
      }
  }
}

onMounted(() => {
  loadCharts()
  loadFields()
})
</script>

<style scoped>
.chart-management {
  max-width: 1200px;
  margin: 0 auto;
}

/* ============ 顶部操作栏 ============ */
.top-bar {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.add-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 20px;
  background: linear-gradient(135deg, #7c3aed, #6d28d9);
  border: none;
  border-radius: var(--radius-sm);
  color: #fff;
  font-size: 14px;
  font-family: inherit;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.add-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 16px rgba(139, 92, 246, 0.4);
}

.search-box {
  flex: 1;
  position: relative;
}

.search-icon {
  position: absolute;
  left: 14px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-muted);
  pointer-events: none;
}

.search-input {
  width: 100%;
  padding: 10px 16px 10px 42px;
  background: rgba(30, 27, 75, 0.55);
  border: 1px solid rgba(139, 92, 246, 0.15);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-size: 14px;
  font-family: inherit;
  outline: none;
  transition: all 0.3s ease;
}

.search-input::placeholder {
  color: var(--text-muted);
  font-size: 13px;
}

.search-input:focus {
  border-color: rgba(139, 92, 246, 0.45);
  box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.1);
}

/* ============ 图表卡片网格 ============ */
.chart-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 16px;
}

.chart-card {
  background: rgba(30, 27, 75, 0.55);
  border: 1px solid rgba(139, 92, 246, 0.12);
  border-radius: var(--radius-md);
  padding: 20px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.chart-card:hover {
  border-color: rgba(139, 92, 246, 0.3);
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.3);
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.card-actions {
  display: flex;
  gap: 6px;
}

.action-btn {
  padding: 4px;
  background: transparent;
  border: 1px solid transparent;
  border-radius: 4px;
  color: var(--text-muted);
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
}

.edit-btn:hover {
  color: #a78bfa;
  border-color: rgba(139, 92, 246, 0.3);
  background: rgba(139, 92, 246, 0.08);
}

.delete-btn:hover {
  color: #fca5a5;
  border-color: rgba(239, 68, 68, 0.3);
  background: rgba(239, 68, 68, 0.08);
}

.card-meta {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.meta-tag {
  padding: 2px 10px;
  background: rgba(139, 92, 246, 0.15);
  border-radius: 12px;
  font-size: 12px;
  color: #a78bfa;
}

.meta-field {
  font-size: 12px;
  color: var(--text-muted);
  padding: 2px 8px;
  background: rgba(255, 255, 255, 0.04);
  border-radius: 4px;
}

.card-desc {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 8px;
  line-height: 1.5;
}

.card-time {
  font-size: 11px;
  color: var(--text-muted);
}

/* ============ 空状态 ============ */
.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 60px 20px;
  color: var(--text-muted);
}

.empty-state svg {
  margin-bottom: 16px;
  opacity: 0.4;
}

.empty-state p {
  font-size: 16px;
  margin-bottom: 4px;
}

.empty-hint {
  font-size: 13px !important;
  opacity: 0.7;
}

/* ============ 加载状态 ============ */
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

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* ============ 搜索结果 ============ */
.search-results {
  margin-top: 8px;
}

.results-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.results-header h3 {
  font-size: 16px;
  color: var(--text-primary);
}

.clear-search-btn {
  padding: 6px 14px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  font-size: 13px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.2s ease;
}

.clear-search-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: var(--text-primary);
}

.result-card {
  background: rgba(30, 27, 75, 0.55);
  border: 1px solid rgba(139, 92, 246, 0.15);
  border-radius: var(--radius-md);
  padding: 20px;
  margin-bottom: 18px;
}

.result-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 6px;
}

.result-meta {
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 14px;
}

.result-chart {
  width: 100%;
  height: 300px;
}

/* ============ 弹窗 ============ */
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
  width: 640px;
  max-width: 92vw;
  max-height: 85vh;
  overflow-y: auto;
  padding: 32px;
  background: rgba(30, 27, 75, 0.92);
  border: 1px solid rgba(139, 92, 246, 0.2);
  border-radius: var(--radius-lg);
  box-shadow: 0 8px 48px rgba(0, 0, 0, 0.5);
  animation: fadeInUp 0.3s ease;
}

@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

.modal-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 24px;
}

.form-row {
  display: flex;
  gap: 16px;
}

.form-row .form-group {
  flex: 1;
}

.form-group {
  margin-bottom: 16px;
}

.form-label {
  display: block;
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 6px;
  font-weight: 500;
}

.form-input {
  width: 100%;
  padding: 10px 14px;
  background: rgba(12, 10, 62, 0.55);
  border: 1px solid rgba(139, 92, 246, 0.15);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-size: 14px;
  font-family: inherit;
  outline: none;
  transition: all 0.3s ease;
}

.form-input:focus {
  border-color: rgba(139, 92, 246, 0.4);
  box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.08);
}

.form-select {
  cursor: pointer;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%2394a3b8' stroke-width='2'%3E%3Cpolyline points='6,9 12,15 18,9'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 12px center;
  padding-right: 36px;
}

.form-select option {
  background: #1e1b4b;
  color: var(--text-primary);
}

.form-textarea {
  resize: vertical;
  min-height: 60px;
}

.form-actions {
  margin-bottom: 16px;
}

.generate-btn {
  padding: 10px 24px;
  background: rgba(139, 92, 246, 0.15);
  border: 1px solid rgba(139, 92, 246, 0.3);
  border-radius: var(--radius-sm);
  color: #a78bfa;
  font-size: 14px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.3s ease;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.generate-btn:hover:not(:disabled) {
  background: rgba(139, 92, 246, 0.25);
  border-color: rgba(139, 92, 246, 0.5);
}

.generate-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* ============ 预览区 ============ */
.preview-section {
  margin-bottom: 20px;
}

.preview-section h4 {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 10px;
}

.preview-table-wrapper {
  max-height: 240px;
  overflow-y: auto;
  border: 1px solid rgba(139, 92, 246, 0.12);
  border-radius: var(--radius-sm);
}

.preview-table {
  width: 100%;
  border-collapse: collapse;
}

.preview-table th,
.preview-table td {
  padding: 8px 14px;
  text-align: left;
  font-size: 13px;
  border-bottom: 1px solid rgba(139, 92, 246, 0.08);
}

.preview-table th {
  background: rgba(139, 92, 246, 0.1);
  color: var(--text-secondary);
  font-weight: 500;
}

.preview-table td {
  color: var(--text-primary);
}

.preview-hint {
  text-align: center;
  padding: 8px;
  font-size: 12px;
  color: var(--text-muted);
}

/* ============ 弹窗底部按钮 ============ */
.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 8px;
}

.modal-btn {
  padding: 10px 24px;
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
  font-weight: 500;
}

.confirm-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 16px rgba(139, 92, 246, 0.4);
}

.confirm-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-spinner {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

/* ============ 图表预览弹窗 ============ */
.preview-modal {
  width: 860px;
  max-width: 94vw;
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.preview-header .modal-title {
  margin-bottom: 0;
}

.close-btn {
  padding: 6px;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
}

.close-btn:hover {
  color: var(--text-primary);
  border-color: rgba(255, 255, 255, 0.2);
}

.preview-chart-wrapper {
  margin-bottom: 16px;
}

.preview-chart-body {
  width: 100%;
  height: 420px;
}

.loading-small {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 420px;
  gap: 12px;
  color: var(--text-muted);
  font-size: 14px;
}

.preview-info {
  border-top: 1px solid rgba(139, 92, 246, 0.1);
  padding-top: 14px;
}

.preview-meta {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.preview-desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
}

/* ============ 响应式 ============ */
@media (max-width: 768px) {
  .top-bar {
    flex-direction: column;
  }

  .add-btn {
    width: 100%;
    justify-content: center;
  }

  .form-row {
    flex-direction: column;
    gap: 0;
  }
}
</style>
