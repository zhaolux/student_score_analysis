<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">Task Center</p>
        <h1>异步任务中心</h1>
      </div>
      <el-button type="primary" :loading="loading" @click="loadTasks">刷新任务</el-button>
    </div>

    <div class="info-panel">
      <h2>任务列表</h2>
      <el-table :data="tasks" border style="width: 100%">
        <el-table-column prop="task_name" label="任务名称" min-width="220" />
        <el-table-column prop="task_type" label="类型" min-width="130" />
        <el-table-column label="状态" min-width="120">
          <template #default="{ row }">
            <el-tag :type="tagType(row.status)">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="batch_id" label="批次 ID" min-width="240" />
        <el-table-column label="导出文件" min-width="280">
          <template #default="{ row }">
            <a
              v-if="row.result_path"
              :href="buildReportDownloadUrl(row.result_path)"
              target="_blank"
              rel="noreferrer"
              class="download-link"
            >
              {{ fileName(row.result_path) }}
            </a>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" min-width="220" />
        <el-table-column prop="updated_at" label="更新时间" min-width="220" />
        <el-table-column prop="error_message" label="错误信息" min-width="220" />
        <el-table-column v-if="admin" label="操作" min-width="120" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="handleRetry(row.task_id)">重试</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </section>
</template>

<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRoute, useRouter } from 'vue-router'
import { isAdmin } from '../../utils/auth'

import {
  buildReportDownloadUrl,
  fetchTaskStatus,
  fetchTasks,
  retryTask,
  type TaskListItem,
} from '../../api/score/index'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const tasks = ref<TaskListItem[]>([])
const admin = isAdmin()
let pollingTimer: number | null = null

function tagType(status: string) {
  if (status === 'SUCCESS') return 'success'
  if (status === 'FAILURE') return 'danger'
  if (status === 'STARTED') return 'warning'
  return 'info'
}

function fileName(path: string) {
  return path.split('/').pop() ?? path
}

async function loadTasks() {
  loading.value = true
  try {
    tasks.value = await fetchTasks()
  } catch (error) {
    ElMessage.error('加载任务失败')
  } finally {
    loading.value = false
  }
}

async function handleRetry(taskId: string) {
  try {
    await retryTask(taskId)
    ElMessage.success('任务已重新提交')
    await loadTasks()
    void router.replace({ path: '/tasks', query: { taskId } })
    startPolling()
  } catch (error) {
    ElMessage.error('任务重试失败')
  }
}

async function pollFocusedTask() {
  const taskId = route.query.taskId
  if (typeof taskId !== 'string' || !taskId) {
    return
  }

  try {
    const status = await fetchTaskStatus(taskId)
    const index = tasks.value.findIndex((item) => item.task_id === taskId)
    if (index >= 0) {
      tasks.value[index] = {
        ...tasks.value[index],
        task_type: status.task_type ?? tasks.value[index].task_type,
        status: status.status,
        batch_id: status.batch_id,
        result_path: status.result_path,
      }
    } else {
      await loadTasks()
    }

    if (status.status === 'SUCCESS' && status.task_type === 'score_analysis' && status.batch_id) {
      ElMessage.success('异步分析已完成')
      stopPolling()
      void router.replace({ path: '/batches', query: { batchId: status.batch_id } })
    } else if (status.status === 'SUCCESS' && status.result_path) {
      ElMessage.success('导出任务已完成')
      stopPolling()
    }

    if (status.status === 'FAILURE') {
      ElMessage.error('任务执行失败')
      stopPolling()
    }
  } catch (error) {
    stopPolling()
  }
}

function startPolling() {
  if (pollingTimer !== null) {
    window.clearInterval(pollingTimer)
  }
  pollingTimer = window.setInterval(() => {
    void pollFocusedTask()
  }, 3000)
}

function stopPolling() {
  if (pollingTimer !== null) {
    window.clearInterval(pollingTimer)
    pollingTimer = null
  }
}

onMounted(() => {
  void loadTasks()
  if (typeof route.query.taskId === 'string') {
    startPolling()
    void pollFocusedTask()
  }
})

onUnmounted(() => {
  stopPolling()
})
</script>
