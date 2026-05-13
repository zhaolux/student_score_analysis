<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">Batch Center</p>
        <h1>考试批次中心</h1>
      </div>
      <div class="action-row">
        <el-button v-if="admin" type="warning" :disabled="!detail" @click="handleExportBatch">导出当前报告</el-button>
        <el-button v-if="admin" type="danger" :disabled="!detail" @click="handleDeleteBatch">删除当前批次</el-button>
        <el-button type="primary" :loading="loading" @click="loadBatches">刷新列表</el-button>
      </div>
    </div>

    <div class="panel-grid analysis-layout">
      <div class="info-panel">
        <h2>批次列表</h2>
        <el-table :data="batches" border highlight-current-row @current-change="handleSelectBatch">
          <el-table-column prop="batch_name" label="批次名称" min-width="220" />
          <el-table-column prop="source_type" label="来源" min-width="120" />
          <el-table-column prop="student_count" label="人数" min-width="100" />
          <el-table-column prop="created_at" label="创建时间" min-width="220" />
        </el-table>
      </div>

      <div class="info-panel">
        <div class="answer-head">
          <h2>批次详情</h2>
          <el-tag v-if="detail" type="info">{{ detail.student_count }} 人</el-tag>
        </div>
        <div v-if="detail" class="detail-meta">
          <div>名称：{{ detail.batch_name }}</div>
          <div>来源：{{ detail.source_type }}</div>
          <div>创建时间：{{ detail.created_at }}</div>
        </div>
        <div v-else class="answer-body">选择左侧批次后查看明细。</div>
      </div>
    </div>

    <div class="panel-grid" v-if="detail">
      <div class="info-panel">
        <h2>班级总分对比</h2>
        <div class="chart-panel">
          <VChart class="chart" :option="classChartOption" autoresize />
        </div>
      </div>
      <div class="info-panel">
        <h2>学科平均分</h2>
        <div class="chart-panel">
          <VChart class="chart" :option="subjectChartOption" autoresize />
        </div>
      </div>
    </div>

    <div class="info-panel" v-if="detail">
      <h2>成绩明细</h2>
      <el-table :data="detail.scores" border style="width: 100%">
        <el-table-column prop="grade_rank" label="年级排名" width="90" />
        <el-table-column prop="student_name" label="姓名" min-width="120" />
        <el-table-column prop="class_name" label="班级" min-width="140" />
        <el-table-column prop="chinese" label="语文" width="90" />
        <el-table-column prop="math" label="数学" width="90" />
        <el-table-column prop="english" label="英语" width="90" />
        <el-table-column prop="total_score" label="总分" width="90" />
        <el-table-column prop="average_score" label="平均分" width="100" />
        <el-table-column prop="risk_flags" label="风险标记" min-width="180" />
      </el-table>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { use } from 'echarts/core'
import { BarChart } from 'echarts/charts'
import { GridComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import VChart from 'vue-echarts'
import { useRoute, useRouter } from 'vue-router'
import { isAdmin } from '../../utils/auth'

import {
  deleteBatch,
  exportBatchReport,
  fetchBatchDetail,
  fetchBatches,
  type BatchDetailResponse,
  type BatchListItem,
} from '../../api/score/index'

use([BarChart, GridComponent, TooltipComponent, CanvasRenderer])

const route = useRoute()
const router = useRouter()
const admin = isAdmin()
const loading = ref(false)
const batches = ref<BatchListItem[]>([])
const detail = ref<BatchDetailResponse | null>(null)

async function loadBatches() {
  loading.value = true
  try {
    batches.value = await fetchBatches()
    const routeBatchId = typeof route.query.batchId === 'string' ? route.query.batchId : null
    if (routeBatchId) {
      await loadBatchDetail(routeBatchId)
    } else if (batches.value.length > 0 && !detail.value) {
      await loadBatchDetail(batches.value[0].id)
    }
  } catch (error) {
    ElMessage.error('加载批次失败')
  } finally {
    loading.value = false
  }
}

async function loadBatchDetail(batchId: string) {
  try {
    detail.value = await fetchBatchDetail(batchId)
  } catch (error) {
    ElMessage.error('加载批次详情失败')
  }
}

function handleSelectBatch(batch: BatchListItem | undefined) {
  if (batch) {
    void loadBatchDetail(batch.id)
  }
}

onMounted(() => {
  void loadBatches()
})

async function handleDeleteBatch() {
  if (!detail.value) {
    return
  }

  try {
    await deleteBatch(detail.value.id)
    ElMessage.success('批次已删除')
    detail.value = null
    await loadBatches()
    void router.replace({ path: '/batches' })
  } catch (error) {
    ElMessage.error('删除批次失败')
  }
}

async function handleExportBatch() {
  if (!detail.value) {
    return
  }

  try {
    const task = await exportBatchReport(detail.value.id)
    ElMessage.success('导出任务已提交')
    void router.push({ path: '/tasks', query: { taskId: task.task_id } })
  } catch (error) {
    ElMessage.error('导出任务提交失败')
  }
}

const classChartOption = computed(() => {
  const scores = detail.value?.scores ?? []
  const grouped = new Map<string, { total: number; count: number }>()

  scores.forEach((item) => {
    const current = grouped.get(item.class_name) ?? { total: 0, count: 0 }
    current.total += item.total_score
    current.count += 1
    grouped.set(item.class_name, current)
  })

  const labels = [...grouped.keys()]
  const values = labels.map((label) => {
    const item = grouped.get(label)!
    return Number((item.total / item.count).toFixed(2))
  })

  return {
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 30, bottom: 30 },
    xAxis: {
      type: 'category',
      data: labels,
      axisLabel: { color: '#8ea0c0' },
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#8ea0c0' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } },
    },
    series: [
      {
        type: 'bar',
        data: values,
        itemStyle: {
          color: '#4cc9f0',
          borderRadius: [10, 10, 0, 0],
        },
      },
    ],
  }
})

const subjectChartOption = computed(() => {
  const scores = detail.value?.scores ?? []
  if (scores.length === 0) {
    return { xAxis: { type: 'category', data: [] }, yAxis: { type: 'value' }, series: [] }
  }

  const chinese = scores.reduce((sum, item) => sum + item.chinese, 0) / scores.length
  const math = scores.reduce((sum, item) => sum + item.math, 0) / scores.length
  const english = scores.reduce((sum, item) => sum + item.english, 0) / scores.length

  return {
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 30, bottom: 30 },
    xAxis: {
      type: 'category',
      data: ['语文', '数学', '英语'],
      axisLabel: { color: '#8ea0c0' },
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#8ea0c0' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } },
    },
    series: [
      {
        type: 'bar',
        data: [
          Number(chinese.toFixed(2)),
          Number(math.toFixed(2)),
          Number(english.toFixed(2)),
        ],
        itemStyle: {
          color: '#ffd166',
          borderRadius: [10, 10, 0, 0],
        },
      },
    ],
  }
})
</script>
