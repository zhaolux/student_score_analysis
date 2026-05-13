import { http } from '../http'
import type { MultiExamScoreRecord } from '../../data/mockMultiExamScores'

export interface ScoreRecord {
  姓名: string
  班级: string
  语文: number
  数学: number
  英语: number
}

export interface AnalysisResponse {
  batch_id: string | null
  summary: Record<string, string | number>
  class_summary: Array<Record<string, string | number>>
  weak_students: Array<Record<string, string | number>>
  cache_hit: boolean
}

export interface BatchListItem {
  id: string
  batch_name: string
  source_type: string
  student_count: number
  created_at: string
}

export interface BatchScoreItem {
  id: number
  student_name: string
  class_name: string
  chinese: number
  math: number
  english: number
  total_score: number
  average_score: number
  class_rank: number
  grade_rank: number
  risk_flags: string | null
}

export interface BatchDetailResponse {
  id: string
  batch_name: string
  source_type: string
  student_count: number
  created_at: string
  scores: BatchScoreItem[]
}

export interface TaskListItem {
  task_id: string
  task_name: string
  task_type: string
  status: string
  batch_id: string | null
  result_path: string | null
  error_message: string | null
  created_at: string
  updated_at: string
}

export interface AnalysisTaskSubmitResponse {
  task_id: string
  status: string
  batch_id: string | null
}

export interface TaskStatusResponse {
  task_id: string
  task_type: string | null
  status: string
  batch_id: string | null
  result_path: string | null
  result: AnalysisResponse | null
}

export interface UploadAnalysisResponse {
  filename: string
  record_count: number
  task: AnalysisTaskSubmitResponse | null
  analysis: AnalysisResponse | null
}

export interface MultiExamAnalysisResponse {
  batch_id: string | null
  overview: Record<string, string | number>
  subject_trend: Array<Record<string, string | number>>
  class_trend: Array<Record<string, string | number>>
  student_trend: Array<Record<string, string | number>>
  improved_students: Array<Record<string, string | number>>
  declined_students: Array<Record<string, string | number>>
  risk_students: Array<Record<string, string | number>>
}

export interface MultiExamBatchListItem {
  id: string
  batch_name: string
  source_type: string
  student_count: number
  exam_count: number
  record_count: number
  created_at: string
}

export interface MultiExamBatchDetailResponse extends MultiExamAnalysisResponse {
  id: string
  batch_name: string
  source_type: string
  student_count: number
  exam_count: number
  record_count: number
  created_at: string
}

export interface AuditLogItem {
  id: number
  actor: string
  action: string
  resource_type: string
  resource_id: string | null
  detail: string | null
  created_at: string
}

export interface AuditLogFilters {
  limit?: number
  actor?: string
  action?: string
  resource_type?: string
  date_from?: string
  date_to?: string
}

function buildBatchName() {
  return `考试批次 ${new Date().toLocaleString('zh-CN')}`
}

export async function analyzeScores(records: ScoreRecord[]) {
  const { data } = await http.post<AnalysisResponse>('/scores/analyze', {
    batch_name: buildBatchName(),
    records,
  })
  return data
}

export async function analyzeScoresAsync(records: ScoreRecord[]) {
  const { data } = await http.post<AnalysisTaskSubmitResponse>('/scores/analyze/async', {
    batch_name: buildBatchName(),
    records,
  })
  return data
}

export async function analyzeScoresByUpload(file: File, asyncMode = false) {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('batch_name', buildBatchName())
  formData.append('async_mode', String(asyncMode))

  const { data } = await http.post<UploadAnalysisResponse>('/scores/analyze/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function analyzeMultiExamScores(records: MultiExamScoreRecord[]) {
  const { data } = await http.post<MultiExamAnalysisResponse>('/scores/trends/analyze', {
    records,
  })
  return data
}

export async function analyzeMultiExamScoresByUpload(file: File) {
  const formData = new FormData()
  formData.append('file', file)

  const { data } = await http.post<MultiExamAnalysisResponse>('/scores/trends/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function fetchMultiExamBatches() {
  const { data } = await http.get<MultiExamBatchListItem[]>('/scores/trends/batches')
  return data
}

export async function fetchMultiExamBatchDetail(batchId: string) {
  const { data } = await http.get<MultiExamBatchDetailResponse>(`/scores/trends/batches/${batchId}`)
  return data
}

export async function deleteMultiExamBatch(batchId: string) {
  const { data } = await http.delete<{ success: boolean; message: string }>(`/scores/trends/batches/${batchId}`)
  return data
}

export async function exportMultiExamBatch(batchId: string) {
  const { data } = await http.post<AnalysisTaskSubmitResponse>(`/scores/trends/batches/${batchId}/export`)
  return data
}

export async function fetchBatches() {
  const { data } = await http.get<BatchListItem[]>('/scores/batches')
  return data
}

export async function fetchBatchDetail(batchId: string) {
  const { data } = await http.get<BatchDetailResponse>(`/scores/batches/${batchId}`)
  return data
}

export async function fetchTasks() {
  const { data } = await http.get<TaskListItem[]>('/scores/tasks')
  return data
}

export async function fetchTaskStatus(taskId: string) {
  const { data } = await http.get<TaskStatusResponse>(`/scores/tasks/${taskId}`)
  return data
}

export async function deleteBatch(batchId: string) {
  const { data } = await http.delete<{ success: boolean; message: string }>(`/scores/batches/${batchId}`)
  return data
}

export async function retryTask(taskId: string) {
  const { data } = await http.post<{ success: boolean; message: string; task_id: string | null }>(
    `/scores/tasks/${taskId}/retry`,
  )
  return data
}

export async function exportBatchReport(batchId: string) {
  const { data } = await http.post<AnalysisTaskSubmitResponse>(`/scores/batches/${batchId}/export`)
  return data
}

export async function exportMultiExamReport(records: MultiExamScoreRecord[]) {
  const { data } = await http.post<AnalysisTaskSubmitResponse>('/scores/trends/export', {
    records,
  })
  return data
}

export function buildReportDownloadUrl(path: string) {
  return `/api/reports/download?path=${encodeURIComponent(path)}`
}

export async function fetchAuditLogs(filters: AuditLogFilters = {}) {
  const { data } = await http.get<AuditLogItem[]>('/scores/audit', {
    params: {
      limit: filters.limit ?? 100,
      actor: filters.actor || undefined,
      action: filters.action || undefined,
      resource_type: filters.resource_type || undefined,
      date_from: filters.date_from || undefined,
      date_to: filters.date_to || undefined,
    },
  })
  return data
}

export async function exportAuditLogs(filters: AuditLogFilters = {}) {
  const response = await http.get<Blob>('/scores/audit/export', {
    params: {
      limit: filters.limit ?? 200,
      actor: filters.actor || undefined,
      action: filters.action || undefined,
      resource_type: filters.resource_type || undefined,
      date_from: filters.date_from || undefined,
      date_to: filters.date_to || undefined,
    },
    responseType: 'blob',
  })
  return response.data
}
