<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">Trend Batch Center</p>
        <h1>趋势批次中心</h1>
      </div>
      <div class="action-row">
        <el-button v-if="admin" type="warning" :disabled="!detail" @click="handleExportBatch">导出当前趋势报告</el-button>
        <el-button v-if="admin" type="danger" :disabled="!detail" @click="handleDeleteBatch">删除当前趋势批次</el-button>
        <el-button type="primary" :loading="loading" @click="loadBatches">刷新列表</el-button>
      </div>
    </div>

    <div class="panel-grid analysis-layout">
      <div class="info-panel">
        <h2>趋势批次列表</h2>
        <el-table :data="batches" border highlight-current-row @current-change="handleSelectBatch">
          <el-table-column prop="batch_name" label="批次名称" min-width="220" />
          <el-table-column prop="exam_count" label="考试次数" min-width="100" />
          <el-table-column prop="student_count" label="学生数" min-width="100" />
          <el-table-column prop="record_count" label="记录数" min-width="100" />
          <el-table-column prop="created_at" label="创建时间" min-width="220" />
        </el-table>
      </div>

      <div class="info-panel">
        <h2>批次信息</h2>
        <div v-if="detail" class="answer-body">
          批次名称：{{ detail.batch_name }}
          <br />
          数据来源：{{ detail.source_type }}
          <br />
          考试次数：{{ detail.exam_count }}
          <br />
          学生数：{{ detail.student_count }}
          <br />
          记录数：{{ detail.record_count }}
        </div>
        <div v-else class="answer-body">选择左侧趋势批次后查看详情。</div>
      </div>
    </div>

    <div class="panel-grid" v-if="detail">
      <div class="info-panel">
        <h2>学科趋势</h2>
        <div class="chart-panel">
          <VChart class="chart" :option="subjectTrendOption" autoresize />
        </div>
      </div>
      <div class="info-panel">
        <h2>班级趋势</h2>
        <div class="chart-panel">
          <VChart class="chart" :option="classTrendOption" autoresize />
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { use } from 'echarts/core'
import { LineChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import VChart from 'vue-echarts'
import { useRoute, useRouter } from 'vue-router'
import { isAdmin } from '../../utils/auth'

import {
  deleteMultiExamBatch,
  exportMultiExamBatch,
  fetchMultiExamBatchDetail,
  fetchMultiExamBatches,
  type MultiExamBatchDetailResponse,
  type MultiExamBatchListItem,
} from '../../api/score/index'

use([LineChart, GridComponent, TooltipComponent, LegendComponent, CanvasRenderer])

const route = useRoute()
const router = useRouter()
const admin = isAdmin()
const loading = ref(false)
const batches = ref<MultiExamBatchListItem[]>([])
const detail = ref<MultiExamBatchDetailResponse | null>(null)

async function loadBatches() {
  loading.value = true
  try {
    batches.value = await fetchMultiExamBatches()
    const routeBatchId = typeof route.query.batchId === 'string' ? route.query.batchId : null
    if (routeBatchId) {
      await loadDetail(routeBatchId)
    } else if (batches.value.length > 0 && !detail.value) {
      await loadDetail(batches.value[0].id)
    }
  } catch (error) {
    ElMessage.error('加载趋势批次失败')
  } finally {
    loading.value = false
  }
}

async function loadDetail(batchId: string) {
  try {
    detail.value = await fetchMultiExamBatchDetail(batchId)
  } catch (error) {
    ElMessage.error('加载趋势批次详情失败')
  }
}

function handleSelectBatch(batch: MultiExamBatchListItem | undefined) {
  if (batch) {
    void loadDetail(batch.id)
  }
}

async function handleDeleteBatch() {
  if (!detail.value) {
    return
  }

  try {
    await deleteMultiExamBatch(detail.value.id)
    ElMessage.success('趋势批次已删除')
    detail.value = null
    await loadBatches()
    void router.replace({ path: '/trend-batches' })
  } catch (error) {
    ElMessage.error('删除趋势批次失败')
  }
}

async function handleExportBatch() {
  if (!detail.value) {
    return
  }

  try {
    const task = await exportMultiExamBatch(detail.value.id)
    ElMessage.success('趋势报告导出任务已提交')
    void router.push({ path: '/tasks', query: { taskId: task.task_id } })
  } catch (error) {
    ElMessage.error('趋势报告导出失败')
  }
}

onMounted(() => {
  void loadBatches()
})

const subjectTrendOption = computed(() => {
  const trend = detail.value?.subject_trend ?? []
  const labels = trend.map((item) => item['考试名称'])
  return {
    tooltip: { trigger: 'axis' },
    legend: { textStyle: { color: '#d7dfef' } },
    grid: { left: 40, right: 20, top: 40, bottom: 30 },
    xAxis: { type: 'category', data: labels, axisLabel: { color: '#8ea0c0' } },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#8ea0c0' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } },
    },
    series: [
      { name: '语文', type: 'line', data: trend.map((item) => item['语文']), smooth: true },
      { name: '数学', type: 'line', data: trend.map((item) => item['数学']), smooth: true },
      { name: '英语', type: 'line', data: trend.map((item) => item['英语']), smooth: true },
    ],
  }
})

const classTrendOption = computed(() => {
  const trend = detail.value?.class_trend ?? []
  const labels = [...new Set(trend.map((item) => item['考试名称']))]
  const classes = [...new Set(trend.map((item) => item['班级']))]
  return {
    tooltip: { trigger: 'axis' },
    legend: { textStyle: { color: '#d7dfef' } },
    grid: { left: 40, right: 20, top: 40, bottom: 30 },
    xAxis: { type: 'category', data: labels, axisLabel: { color: '#8ea0c0' } },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#8ea0c0' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } },
    },
    series: classes.map((className) => ({
      name: className,
      type: 'line',
      smooth: true,
      data: labels.map((examName) => {
        const row = trend.find((item) => item['班级'] === className && item['考试名称'] === examName)
        return row?.['平均总分'] ?? null
      }),
    })),
  }
})
</script>
