<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { Search } from 'lucide-vue-next'
import Chart from 'chart.js/auto'
import DataPreviewModal from '../components/DataPreviewModal.vue'
import { previewData, scanAlerts } from '../api/client'

const emit = defineEmits(['ask'])

const trendCanvas = ref(null)
const pieCanvas = ref(null)
const alerts = ref([])
const isScanning = ref(false)
const alertStatus = ref('点击"一键巡检"扫描数据')
const modal = reactive({
  open: false,
  title: '数据预览',
  content: ''
})

let trendChart
let pieChart

const dashboardDate = computed(() => {
  return new Date().toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  })
})

const kpis = [
  {
    label: '昨日全域 GMV',
    value: '¥185.0',
    unit: '万',
    trend: '↑ 12.5% 环比'
  },
  {
    label: '昨日净利润 (预估)',
    value: '-¥2.4',
    unit: '万',
    trend: '净利率 -1.3%',
    danger: true
  },
  {
    label: '综合退货率',
    value: '28.4%',
    trend: '行业均值 15%',
    warning: true
  },
  {
    label: '库存周转',
    value: '3.3',
    unit: '天',
    trend: '缺货风险',
    orange: true
  }
]

onMounted(() => {
  trendChart = new Chart(trendCanvas.value, {
    type: 'line',
    data: {
      labels: ['周一', '周二', '周三', '周四', '周五', '周六', '昨日'],
      datasets: [
        {
          label: 'GMV (万)',
          data: [45, 52, 48, 61, 55, 120, 185],
          borderColor: '#94a3b8',
          borderDash: [5, 5],
          tension: 0.3,
          yAxisID: 'y'
        },
        {
          label: '净利润 (万)',
          data: [2.1, 2.8, 2.2, 3.5, 2.9, -0.5, -2.4],
          borderColor: '#ef4444',
          backgroundColor: 'rgba(239,68,68,0.08)',
          fill: true,
          tension: 0.3,
          yAxisID: 'y1'
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'top',
          labels: { boxWidth: 12, font: { size: 10 } }
        }
      },
      scales: {
        y: { type: 'linear', display: true, position: 'left' },
        y1: { type: 'linear', display: true, position: 'right', grid: { drawOnChartArea: false } }
      }
    }
  })

  pieChart = new Chart(pieCanvas.value, {
    type: 'doughnut',
    data: {
      labels: ['天猫', '抖音'],
      datasets: [{ data: [4.2, 2.4], backgroundColor: ['#3b82f6', '#ef4444'], borderWidth: 0 }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '65%',
      plugins: { legend: { display: false } }
    }
  })
})

onBeforeUnmount(() => {
  trendChart?.destroy()
  pieChart?.destroy()
})

async function runScan() {
  isScanning.value = true
  alertStatus.value = '正在扫描数据源...'

  try {
    const data = await scanAlerts()
    alerts.value = data.alerts ?? []

    if (alerts.value.length > 0) {
      alertStatus.value = `${alerts.value.length} 条预警 @ ${new Date(data.scan_time).toLocaleTimeString()}`
    } else {
      alertStatus.value = '无异常'
    }
  } catch (error) {
    alerts.value = [
      {
        id: 'scan-error',
        severity: 'high',
        title: '巡检失败',
        description: error.message,
        query: ''
      }
    ]
    alertStatus.value = '扫描失败'
  } finally {
    isScanning.value = false
    await nextTick()
  }
}

async function openPreview(source) {
  modal.open = true
  modal.title = `数据预览: ${source.toUpperCase()}`
  modal.content = 'Loading...'

  try {
    const data = await previewData()

    if (source === 'douyin' && data.douyin) {
      modal.content = JSON.stringify(data.douyin, null, 2)
    } else if (source === 'erp' && data.erp) {
      modal.content = JSON.stringify(data.erp, null, 2)
    } else if (source === 'tmall') {
      modal.content = '// Tmall API Mocking\n' + JSON.stringify({ status: 'ok', gmv: 35000 }, null, 2)
    } else {
      modal.content = '当前数据源暂无可预览数据'
    }
  } catch (error) {
    modal.content = `Error: ${error.message}`
  }
}

function closePreview() {
  modal.open = false
}

function triggerFromAlert(alert) {
  if (alert.query) {
    emit('ask', alert.query)
  }
}
</script>

<template>
  <div class="page animate-fade-in">
    <header class="page-header">
      <div>
        <h1 class="page-title">经营驾驶舱</h1>
        <p class="page-subtitle">数据切片: <span>{{ dashboardDate }}</span></p>
      </div>
      <button class="button-primary" type="button" :disabled="isScanning" @click="runScan">
        <Search :size="16" />
        <span :class="{ 'animate-pulse': isScanning }">{{ isScanning ? '扫描中...' : '一键巡检' }}</span>
      </button>
    </header>

    <div class="data-strip">
      <div class="data-source-row">
        <span class="data-source-label">数据源:</span>
        <button class="data-source" type="button" @click="openPreview('douyin')">
          🎵 抖音 <span class="status-dot">●</span>
        </button>
        <button class="data-source" type="button" @click="openPreview('tmall')">
          🐱 天猫 <span class="status-dot">●</span>
        </button>
        <button class="data-source" type="button" @click="openPreview('erp')">
          🏢 ERP <span class="status-dot status-dot-blue">●</span>
        </button>
      </div>
      <span class="data-hint">点击可预览</span>
    </div>

    <DataPreviewModal
      :open="modal.open"
      :title="modal.title"
      :content="modal.content"
      @close="closePreview"
    />

    <div class="kpi-grid">
      <div
        v-for="kpi in kpis"
        :key="kpi.label"
        class="kpi-card"
        :class="{ 'is-danger': kpi.danger }"
      >
        <div class="kpi-label" :class="{ 'kpi-label-danger': kpi.danger }">{{ kpi.label }}</div>
        <div class="kpi-value" :class="{ 'kpi-value-danger': kpi.danger }">
          {{ kpi.value }}<span v-if="kpi.unit" class="kpi-unit">{{ kpi.unit }}</span>
        </div>
        <div
          class="kpi-trend"
          :class="{
            'kpi-trend-danger': kpi.danger,
            'kpi-trend-muted': kpi.warning,
            'kpi-trend-warning': kpi.orange
          }"
        >
          {{ kpi.trend }}
        </div>
      </div>
    </div>

    <div class="chart-grid">
      <section class="panel">
        <h3 class="panel-title">近 7 日 GMV vs 净利润</h3>
        <div class="chart-box"><canvas ref="trendCanvas"></canvas></div>
      </section>
      <section class="panel">
        <h3 class="panel-title">渠道利润分布</h3>
        <div class="doughnut-box"><canvas ref="pieCanvas"></canvas></div>
        <div class="legend-list">
          <div class="legend-row"><span>🐱 天猫</span><span class="text-success">+4.2w</span></div>
          <div class="legend-row"><span>🎵 抖音</span><span class="text-danger">-2.4w</span></div>
        </div>
      </section>
    </div>

    <h3 class="alerts-heading">
      🔔 智能预警
      <span class="alerts-status">({{ alertStatus }})</span>
    </h3>

    <div class="alerts-list">
      <div v-if="alerts.length === 0" class="empty-alert">
        暂无预警，请点击右上角"一键巡检"开始扫描
      </div>
      <button
        v-for="alert in alerts"
        :key="alert.id"
        class="alert-card animate-fade-in"
        :class="alert.severity === 'high' ? 'is-high' : 'is-medium'"
        type="button"
        @click="triggerFromAlert(alert)"
      >
        <div class="alert-head">
          <h4 class="alert-title">{{ alert.title }}</h4>
          <span class="severity" :class="{ 'is-medium': alert.severity !== 'high' }">
            {{ alert.severity === 'high' ? 'High' : 'Medium' }}
          </span>
        </div>
        <p class="alert-desc">{{ alert.description }}</p>
        <div v-if="alert.query" class="alert-action">点击进入归因分析 →</div>
      </button>
    </div>
  </div>
</template>
