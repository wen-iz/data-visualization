<!--
  SummaryCards.vue —— 数据总览卡片组件
  展示总房源数、平均价格、平均面积、平均年份 四个核心指标
-->
<template>
  <div class="summary-cards">
    <!-- 卡片1：总房源数 -->
    <div class="summary-item glass-card fade-in-up">
      <div class="card-icon card-icon-purple">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="28" height="28">
          <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>
          <polyline points="9,22 9,12 15,12 15,22"/>
        </svg>
      </div>
      <div class="card-info">
        <span class="card-label">总房源数</span>
        <span class="card-value">{{ formatNum(data.total_records) }}</span>
        <span class="card-unit">套</span>
      </div>
    </div>

    <!-- 卡片2：平均价格 -->
    <div class="summary-item glass-card fade-in-up" style="animation-delay: 0.05s">
      <div class="card-icon card-icon-cyan">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="28" height="28">
          <line x1="12" y1="1" x2="12" y2="23"/>
          <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>
        </svg>
      </div>
      <div class="card-info">
        <span class="card-label">平均总价</span>
        <span class="card-value">{{ formatNum(data.avg_price) }}</span>
        <span class="card-unit">万元</span>
      </div>
    </div>

    <!-- 卡片3：平均面积 -->
    <div class="summary-item glass-card fade-in-up" style="animation-delay: 0.1s">
      <div class="card-icon card-icon-green">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="28" height="28">
          <rect x="3" y="3" width="18" height="18" rx="2"/>
          <path d="M3 12h18"/>
        </svg>
      </div>
      <div class="card-info">
        <span class="card-label">平均面积</span>
        <span class="card-value">{{ formatNum(data.avg_area) }}</span>
        <span class="card-unit">㎡</span>
      </div>
    </div>

    <!-- 卡片4：平均年份 -->
    <div class="summary-item glass-card fade-in-up" style="animation-delay: 0.15s">
      <div class="card-icon card-icon-orange">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="28" height="28">
          <circle cx="12" cy="12" r="10"/>
          <polyline points="12,6 12,12 16,14"/>
        </svg>
      </div>
      <div class="card-info">
        <span class="card-label">平均房龄</span>
        <span class="card-value">{{ data.avg_year }}</span>
        <span class="card-unit">年</span>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  data: {
    type: Object,
    default: () => ({})
  }
})

/** 格式化数字，添加逗号 */
function formatNum(val) {
  if (val == null) return '--'
  const num = Number(val)
  if (Number.isInteger(num)) {
    return num.toLocaleString('zh-CN')
  }
  return num.toFixed(2)
}
</script>

<style scoped>
.summary-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 18px;
}

.summary-item {
  display: flex;
  align-items: center;
  gap: 18px;
  padding: 22px 24px;
  position: relative;
  overflow: hidden;
}

.summary-item::after {
  content: '';
  position: absolute;
  top: -30%;
  right: -10%;
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background: currentColor;
  opacity: 0.04;
  pointer-events: none;
}

/* 图标背景 */
.card-icon {
  width: 56px;
  height: 56px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.card-icon-purple {
  background: rgba(99, 102, 241, 0.15);
  color: #818cf8;
}

.card-icon-cyan {
  background: rgba(6, 182, 212, 0.15);
  color: #22d3ee;
}

.card-icon-green {
  background: rgba(16, 185, 129, 0.15);
  color: #34d399;
}

.card-icon-orange {
  background: rgba(245, 158, 11, 0.15);
  color: #fbbf24;
}

/* 文字信息 */
.card-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.card-label {
  font-size: 13px;
  color: var(--text-muted);
  letter-spacing: 1px;
}

.card-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: 1px;
}

.card-unit {
  font-size: 12px;
  color: var(--text-muted);
  margin-left: 2px;
}

/* 响应式 */
@media (max-width: 900px) {
  .summary-cards {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 500px) {
  .summary-cards {
    grid-template-columns: 1fr;
  }
}
</style>
