<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">Trend Workspace</p>
        <h1>多次考试趋势分析</h1>
      </div>
      <div class="action-row">
        <el-button v-if="admin" type="warning" :disabled="rows.length === 0" @click="submitExportTask">导出趋势报告</el-button>
        <el-upload :auto-upload="false" :show-file-list="false" accept=".xlsx,.xls" :on-change="handleUploadChange">
          <el-button>上传趋势 Excel</el-button>
        </el-upload>
        <el-button type="primary" @click="fillMockData">填充示例趋势数据</el-button>
      </div>
    </div>

    <div class="panel-grid analysis-layout">
      <div class="info-panel">
        <h2>趋势原始数据</h2>
        <el-table :data="rows" border style="width: 100%">
          <el-table-column prop="考试名称" label="考试名称" min-width="120" />
          <el-table-column prop="考试日期" label="考试日期" min-width="120" />
          <el-table-column prop="姓名" label="姓名" min-width="100" />
          <el-table-column prop="班级" label="班级" min-width="120" />
          <el-table-column prop="语文" label="语文" width="90" />
          <el-table-column prop="数学" label="数学" width="90" />
          <el-table-column prop="英语" label="英语" width="90" />
        </el-table>
        <div class="action-row">
          <el-button type="success" :loading="loading" @click="submitAnalysis">开始趋势分析</el-button>
        </div>
      </div>

      <div class="info-panel" v-if="result">
        <h2>整体概览</h2>
        <div class="stats-grid compact-grid">
          <StatCard label="学生人数" :value="result.overview['学生人数'] ?? '-'" hint="纳入趋势分析的学生" />
          <StatCard label="班级数量" :value="result.overview['班级数量'] ?? '-'" hint="参与统计的班级" />
          <StatCard label="考试次数" :value="result.overview['考试次数'] ?? '-'" hint="考试批次总数" />
          <StatCard label="记录数" :value="result.overview['数据记录数'] ?? '-'" hint="总样本行数" />
        </div>
      </div>
    </div>

    <div class="panel-grid" v-if="result">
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

    <div class="panel-grid" v-if="result">
      <div class="info-panel">
        <h2>进步学生 TOP10</h2>
        <el-table :data="result.improved_students" border style="width: 100%" />
      </div>
      <div class="info-panel">
        <h2>退步学生 TOP10</h2>
        <el-table :data="result.declined_students" border style="width: 100%" />
      </div>
    </div>

    <div class="info-panel" v-if="result">
      <h2>风险学生预警</h2>
      <el-table :data="result.risk_students" border style="width: 100%" />
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { ElMessage } from 'element-plus'
import type { UploadFile } from 'element-plus'
import { use } from 'echarts/core'
import { LineChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import VChart from 'vue-echarts'
import { useRouter } from 'vue-router'
import { isAdmin } from '../../utils/auth'

import {
  analyzeMultiExamScores,
  analyzeMultiExamScoresByUpload,
  exportMultiExamReport,
  type MultiExamAnalysisResponse,
} from '../../api/score/index'
import StatCard from '../../components/StatCard.vue'
import { mockMultiExamScores, type MultiExamScoreRecord } from '../../data/mockMultiExamScores'

use([LineChart, GridComponent, TooltipComponent, LegendComponent, CanvasRenderer])

const router = useRouter()
const admin = isAdmin()
const rows = ref<MultiExamScoreRecord[]>([])
const result = ref<MultiExamAnalysisResponse | null>(null)
const loading = ref(false)

function fillMockData() {
  rows.value = mockMultiExamScores.map((item) => ({ ...item }))
}

async function submitAnalysis() {
  if (rows.value.length === 0) {
    ElMessage.warning('请先填充或上传趋势数据')
    return
  }

  loading.value = true
  try {
    result.value = await analyzeMultiExamScores(rows.value)
    ElMessage.success('趋势分析完成')
    if (result.value.batch_id) {
      void router.push({ path: '/trend-batches', query: { batchId: result.value.batch_id } })
    }
  } catch (error) {
    ElMessage.error('趋势分析失败')
  } finally {
    loading.value = false
  }
}

async function handleUploadChange(uploadFile: UploadFile) {
  if (!uploadFile.raw) {
    return
  }

  loading.value = true
  try {
    result.value = await analyzeMultiExamScoresByUpload(uploadFile.raw)
    ElMessage.success('趋势 Excel 解析完成')
    if (result.value.batch_id) {
      void router.push({ path: '/trend-batches', query: { batchId: result.value.batch_id } })
    }
  } catch (error) {
    ElMessage.error('趋势 Excel 上传失败')
  } finally {
    loading.value = false
  }
}

async function submitExportTask() {
  if (rows.value.length === 0) {
    ElMessage.warning('请先填充或上传趋势数据')
    return
  }

  try {
    const task = await exportMultiExamReport(rows.value)
    ElMessage.success('趋势导出任务已提交')
    void router.push({ path: '/tasks', query: { taskId: task.task_id } })
  } catch (error) {
    ElMessage.error('趋势导出任务提交失败')
  }
}

const subjectTrendOption = computed(() => {
  const trend = result.value?.subject_trend ?? []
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
  const trend = result.value?.class_trend ?? []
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
