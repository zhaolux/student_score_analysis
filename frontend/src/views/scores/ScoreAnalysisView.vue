<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">Analysis Workspace</p>
        <h1>单次考试成绩分析</h1>
      </div>
      <div class="action-row">
        <el-switch v-model="asyncMode" />
        <span class="switch-label">异步任务模式</span>
        <el-upload :auto-upload="false" :show-file-list="false" accept=".xlsx,.xls" :on-change="handleUploadChange">
          <el-button>上传 Excel</el-button>
        </el-upload>
        <el-button type="primary" @click="fillMockData">填充示例数据</el-button>
      </div>
    </div>

    <div class="panel-grid analysis-layout">
      <div class="info-panel">
        <h2>录入数据</h2>
        <el-table :data="rows" border style="width: 100%">
          <el-table-column label="姓名" min-width="120">
            <template #default="{ row }">
              <el-input v-model="row.姓名" placeholder="姓名" />
            </template>
          </el-table-column>
          <el-table-column label="班级" min-width="140">
            <template #default="{ row }">
              <el-input v-model="row.班级" placeholder="班级" />
            </template>
          </el-table-column>
          <el-table-column label="语文" min-width="110">
            <template #default="{ row }">
              <el-input-number v-model="row.语文" :min="0" :max="150" :step="1" controls-position="right" />
            </template>
          </el-table-column>
          <el-table-column label="数学" min-width="110">
            <template #default="{ row }">
              <el-input-number v-model="row.数学" :min="0" :max="150" :step="1" controls-position="right" />
            </template>
          </el-table-column>
          <el-table-column label="英语" min-width="110">
            <template #default="{ row }">
              <el-input-number v-model="row.英语" :min="0" :max="150" :step="1" controls-position="right" />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="90" fixed="right">
            <template #default="{ $index }">
              <el-button link type="danger" @click="removeRow($index)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>

        <div class="action-row">
          <el-button @click="addRow">新增一行</el-button>
          <el-button type="success" :loading="loading" @click="submitAnalysis">
            {{ asyncMode ? '提交异步分析' : '开始分析' }}
          </el-button>
        </div>
      </div>

      <div class="info-panel" v-if="result">
        <h2>分析摘要</h2>
        <div class="stats-grid compact-grid">
          <StatCard
            v-for="item in summaryCards"
            :key="item.label"
            :label="item.label"
            :value="item.value"
            :hint="item.hint"
          />
        </div>

        <div class="chart-panel">
          <VChart class="chart" :option="chartOption" autoresize />
        </div>

        <div class="tag-row">
          <el-tag :type="result.cache_hit ? 'success' : 'info'">
            {{ result.cache_hit ? '命中缓存' : '实时计算' }}
          </el-tag>
        </div>
      </div>
    </div>

    <div class="panel-grid" v-if="result">
      <div class="info-panel">
        <h2>班级统计</h2>
        <el-table :data="result.class_summary" border style="width: 100%" />
      </div>
      <div class="info-panel">
        <h2>需关注学生</h2>
        <el-table :data="result.weak_students" border style="width: 100%" />
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { ElMessage } from 'element-plus'
import type { UploadFile } from 'element-plus'
import { use } from 'echarts/core'
import { BarChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import VChart from 'vue-echarts'
import { useRouter } from 'vue-router'

import {
  analyzeScores,
  analyzeScoresAsync,
  analyzeScoresByUpload,
  type AnalysisResponse,
  type ScoreRecord,
} from '../../api/score/index'
import StatCard from '../../components/StatCard.vue'
import { mockScores } from '../../data/mockScores'

use([BarChart, GridComponent, TooltipComponent, LegendComponent, CanvasRenderer])

const router = useRouter()
const rows = ref<ScoreRecord[]>([])
const result = ref<AnalysisResponse | null>(null)
const loading = ref(false)
const asyncMode = ref(false)

function fillMockData() {
  rows.value = mockScores.map((item) => ({ ...item }))
}

function addRow() {
  rows.value.push({
    姓名: `学生${rows.value.length + 1}`,
    班级: '高一(1)班',
    语文: 90,
    数学: 90,
    英语: 90,
  })
}

function removeRow(index: number) {
  rows.value.splice(index, 1)
}

async function submitAnalysis() {
  if (rows.value.length === 0) {
    ElMessage.warning('请先录入或填充成绩数据')
    return
  }

  loading.value = true
  try {
    if (asyncMode.value) {
      const task = await analyzeScoresAsync(rows.value)
      ElMessage.success('异步任务已提交')
      void router.push({ path: '/tasks', query: { taskId: task.task_id } })
    } else {
      result.value = await analyzeScores(rows.value)
      ElMessage.success('分析完成')
      if (result.value.batch_id) {
        void router.push({ path: '/batches', query: { batchId: result.value.batch_id } })
      }
    }
  } catch (error) {
    ElMessage.error('分析失败，请检查后端服务')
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
    const response = await analyzeScoresByUpload(uploadFile.raw, asyncMode.value)
    ElMessage.success(`已读取 ${response.record_count} 条记录`)
    if (response.task?.task_id) {
      void router.push({ path: '/tasks', query: { taskId: response.task.task_id } })
      return
    }
    if (response.analysis?.batch_id) {
      void router.push({ path: '/batches', query: { batchId: response.analysis.batch_id } })
    }
  } catch (error) {
    ElMessage.error('Excel 上传分析失败')
  } finally {
    loading.value = false
  }
}

const summaryCards = computed(() => {
  if (!result.value) {
    return []
  }

  const summary = result.value.summary
  return [
    { label: '学生人数', value: summary['学生人数'] ?? '-', hint: '本次分析样本数' },
    { label: '班级数量', value: summary['班级数量'] ?? '-', hint: '参与统计的班级' },
    { label: '平均总分', value: summary['年级平均总分'] ?? '-', hint: '整体成绩水平' },
    { label: '最高总分', value: summary['最高总分'] ?? '-', hint: '尖子生成绩' },
  ]
})

const chartOption = computed(() => {
  const classes = result.value?.class_summary ?? []
  return {
    tooltip: { trigger: 'axis' },
    legend: { textStyle: { color: '#d7dfef' } },
    grid: { left: 40, right: 20, top: 40, bottom: 30 },
    xAxis: {
      type: 'category',
      data: classes.map((item) => item['班级']),
      axisLabel: { color: '#8ea0c0' },
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#8ea0c0' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } },
    },
    series: [
      {
        name: '平均总分',
        type: 'bar',
        data: classes.map((item) => item['平均总分']),
        itemStyle: {
          borderRadius: [10, 10, 0, 0],
          color: '#4cc9f0',
        },
      },
    ],
  }
})
</script>
