<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">Audit Center</p>
        <h1>操作审计中心</h1>
      </div>
      <div class="action-row">
        <el-select v-model="activeFilter" style="width: 180px">
          <el-option label="全部事件" value="all" />
          <el-option label="认证安全" value="auth" />
          <el-option label="数据操作" value="data" />
          <el-option label="任务与导出" value="tasks" />
        </el-select>
        <el-button :loading="exporting" @click="downloadLogs">导出 CSV</el-button>
        <el-button type="primary" :loading="loading" @click="loadLogs">刷新日志</el-button>
      </div>
    </div>

    <div class="info-panel">
      <h2>查询条件</h2>
      <div class="action-row" style="margin-bottom: 16px">
        <el-button size="small" @click="applyPreset('failed-logins')">最近 24 小时登录失败</el-button>
        <el-button size="small" @click="applyPreset('session-activity')">最近 7 天会话事件</el-button>
        <el-button size="small" @click="applyPreset('exports')">最近导出任务</el-button>
        <el-button size="small" @click="applyPreset('batch-deletions')">最近批次删除</el-button>
        <el-button size="small" @click="applyPreset('reset')">清空条件</el-button>
      </div>
      <div class="panel-grid analysis-layout">
        <el-input v-model="filters.actor" placeholder="按操作者筛选" />
        <el-select v-model="filters.action" clearable placeholder="按动作筛选">
          <el-option v-for="item in actionOptions" :key="item" :label="actionLabels[item] || item" :value="item" />
        </el-select>
        <el-select v-model="filters.resourceType" clearable placeholder="按资源类型筛选">
          <el-option v-for="item in resourceOptions" :key="item" :label="resourceLabels[item] || item" :value="item" />
        </el-select>
        <el-date-picker
          v-model="dateRange"
          type="datetimerange"
          range-separator="至"
          start-placeholder="开始时间"
          end-placeholder="结束时间"
          value-format="YYYY-MM-DDTHH:mm:ss"
        />
      </div>
    </div>

    <div class="info-panel">
      <h2>审计日志</h2>
      <el-table :data="filteredLogs" border style="width: 100%">
        <el-table-column prop="created_at" label="时间" min-width="220" />
        <el-table-column prop="actor" label="操作者" min-width="160" />
        <el-table-column label="事件" min-width="180">
          <template #default="{ row }">
            <el-tag :type="row.tagType">{{ row.actionLabel }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="资源" min-width="240">
          <template #default="{ row }">
            <div>{{ row.resourceLabel }}</div>
            <div class="answer-body">{{ row.resource_id || '-' }}</div>
          </template>
        </el-table-column>
        <el-table-column label="明细" min-width="420">
          <template #default="{ row }">
            <div v-if="row.detailLines.length" class="answer-body">
              <div v-for="line in row.detailLines" :key="line">{{ line }}</div>
            </div>
            <span v-else>-</span>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <div class="info-panel">
      <h2>使用说明</h2>
      <div class="answer-body">
        当前已支持认证事件筛选和结构化展示。
        <br />
        `认证安全` 会聚合登录、续期、登出、踢出会话、改密等事件。
        <br />
        `数据操作` 会保留批次、趋势、删除、上传等业务写操作。
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { exportAuditLogs, fetchAuditLogs, type AuditLogItem } from '../../api/score/index'

type FilterType = 'all' | 'auth' | 'data' | 'tasks'
type AuditViewItem = AuditLogItem & {
  actionLabel: string
  resourceLabel: string
  detailLines: string[]
  tagType: '' | 'success' | 'warning' | 'danger' | 'info'
}
type AuditPreset = 'failed-logins' | 'session-activity' | 'exports' | 'batch-deletions' | 'reset'

const loading = ref(false)
const exporting = ref(false)
const logs = ref<AuditLogItem[]>([])
const activeFilter = ref<FilterType>('auth')
const dateRange = ref<[string, string] | []>([])
const filters = reactive({
  actor: '',
  action: '',
  resourceType: '',
})

const authActions = new Set([
  'login_failed',
  'login_success',
  'refresh_session',
  'logout',
  'revoke_user_session',
  'change_password',
  'reset_user_password',
  'create_user',
])

const taskActions = new Set([
  'submit_async_analysis',
  'upload_async_analysis',
  'retry_task',
  'export_batch_report',
  'export_multi_report',
  'export_multi_batch_report',
])

const dataActions = new Set([
  'upload_sync_analysis',
  'delete_exam_batch',
  'delete_multi_exam_batch',
  'analyze_multi_exam',
  'upload_multi_exam',
])

const actionLabels: Record<string, string> = {
  login_failed: '登录失败',
  login_success: '登录成功',
  refresh_session: '刷新会话',
  logout: '退出登录',
  revoke_user_session: '踢出会话',
  change_password: '修改密码',
  reset_user_password: '重置密码',
  create_user: '创建用户',
  submit_async_analysis: '提交异步分析',
  upload_async_analysis: '上传异步分析',
  upload_sync_analysis: '上传同步分析',
  delete_exam_batch: '删除单次批次',
  delete_multi_exam_batch: '删除趋势批次',
  export_batch_report: '导出单次报告',
  export_multi_report: '导出趋势报告',
  export_multi_batch_report: '导出趋势批次报告',
}

const resourceLabels: Record<string, string> = {
  user: '用户',
  user_session: '用户会话',
  exam_batch: '单次考试批次',
  multi_exam_batch: '趋势批次',
  analysis_task: '分析任务',
}

const actionOptions = computed(() =>
  Array.from(new Set([...authActions, ...taskActions, ...dataActions, ...logs.value.map((item) => item.action)])).sort(),
)

const resourceOptions = computed(() =>
  Array.from(new Set(logs.value.map((item) => item.resource_type))).sort(),
)

function formatLocalDateTime(date: Date) {
  const year = date.getFullYear()
  const month = `${date.getMonth() + 1}`.padStart(2, '0')
  const day = `${date.getDate()}`.padStart(2, '0')
  const hours = `${date.getHours()}`.padStart(2, '0')
  const minutes = `${date.getMinutes()}`.padStart(2, '0')
  const seconds = `${date.getSeconds()}`.padStart(2, '0')
  return `${year}-${month}-${day}T${hours}:${minutes}:${seconds}`
}

function buildQueryFilters(limit = 120) {
  return {
    limit,
    actor: filters.actor,
    action: filters.action,
    resource_type: filters.resourceType,
    date_from: Array.isArray(dateRange.value) && dateRange.value[0] ? dateRange.value[0] : undefined,
    date_to: Array.isArray(dateRange.value) && dateRange.value[1] ? dateRange.value[1] : undefined,
  }
}

async function applyPreset(preset: AuditPreset) {
  const now = new Date()
  const start = new Date(now)

  filters.actor = ''
  filters.action = ''
  filters.resourceType = ''

  if (preset === 'reset') {
    activeFilter.value = 'auth'
    dateRange.value = []
    await loadLogs()
    return
  }

  if (preset === 'failed-logins') {
    start.setHours(start.getHours() - 24)
    activeFilter.value = 'auth'
    filters.action = 'login_failed'
    dateRange.value = [formatLocalDateTime(start), formatLocalDateTime(now)]
  }

  if (preset === 'session-activity') {
    start.setDate(start.getDate() - 7)
    activeFilter.value = 'auth'
    filters.resourceType = 'user_session'
    dateRange.value = [formatLocalDateTime(start), formatLocalDateTime(now)]
  }

  if (preset === 'exports') {
    start.setDate(start.getDate() - 7)
    activeFilter.value = 'tasks'
    dateRange.value = [formatLocalDateTime(start), formatLocalDateTime(now)]
  }

  if (preset === 'batch-deletions') {
    start.setDate(start.getDate() - 30)
    activeFilter.value = 'data'
    dateRange.value = [formatLocalDateTime(start), formatLocalDateTime(now)]
  }

  await loadLogs()
}

function parseDetail(detail: string | null) {
  if (!detail) {
    return []
  }

  try {
    const parsed = JSON.parse(detail) as Record<string, unknown>
    return Object.entries(parsed)
      .filter(([, value]) => value !== null && value !== '')
      .map(([key, value]) => `${mapDetailKey(key)}: ${String(value)}`)
  } catch {
    return [detail]
  }
}

function mapDetailKey(key: string) {
  const labels: Record<string, string> = {
    session_id: '会话 ID',
    device_id: '设备 ID',
    device_name: '设备',
    ip_address: 'IP',
    user_agent: 'User-Agent',
    batch_name: '批次名',
    filename: '文件名',
    record_count: '记录数',
    role: '角色',
    email: '邮箱',
  }
  return labels[key] || key
}

function resolveTagType(action: string): AuditViewItem['tagType'] {
  if (action === 'login_failed') {
    return 'danger'
  }
  if (action === 'login_success' || action === 'refresh_session') {
    return 'success'
  }
  if (action.includes('delete') || action.includes('reset') || action.includes('revoke')) {
    return 'warning'
  }
  return 'info'
}

const normalizedLogs = computed<AuditViewItem[]>(() =>
  logs.value.map((log) => ({
    ...log,
    actionLabel: actionLabels[log.action] || log.action,
    resourceLabel: resourceLabels[log.resource_type] || log.resource_type,
    detailLines: parseDetail(log.detail),
    tagType: resolveTagType(log.action),
  })),
)

const filteredLogs = computed(() => {
  if (activeFilter.value === 'all') {
    return normalizedLogs.value
  }
  if (activeFilter.value === 'auth') {
    return normalizedLogs.value.filter((item) => authActions.has(item.action))
  }
  if (activeFilter.value === 'tasks') {
    return normalizedLogs.value.filter((item) => taskActions.has(item.action))
  }
  return normalizedLogs.value.filter((item) => dataActions.has(item.action) || !authActions.has(item.action))
})

async function loadLogs() {
  loading.value = true
  try {
    logs.value = await fetchAuditLogs(buildQueryFilters(120))
  } catch (error) {
    ElMessage.error('加载审计日志失败')
  } finally {
    loading.value = false
  }
}

async function downloadLogs() {
  exporting.value = true
  try {
    const blob = await exportAuditLogs(buildQueryFilters(500))

    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `audit_logs_${new Date().toISOString().slice(0, 19).replace(/[:T]/g, '-')}.csv`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  } catch (error) {
    ElMessage.error('导出审计日志失败')
  } finally {
    exporting.value = false
  }
}

onMounted(() => {
  void loadLogs()
})
</script>
