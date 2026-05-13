<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">AI Studio</p>
        <h1>教学分析 AI 工作台</h1>
      </div>
    </div>

    <div class="panel-grid analysis-layout">
      <div class="info-panel">
        <h2>提问设置</h2>
        <el-form label-position="top">
          <el-form-item label="问题">
            <el-input
              v-model="question"
              type="textarea"
              :rows="8"
              placeholder="例如：根据最近三次考试趋势，如何给高一(2)班制定数学提分方案？"
            />
          </el-form-item>
          <el-form-item label="模型选择">
            <el-select v-model="provider" style="width: 100%">
              <el-option label="自动选择" value="auto" />
              <el-option label="Kimi" value="kimi" />
              <el-option label="OpenAI" value="openai" />
              <el-option label="本地模型" value="local" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-switch v-model="useRag" />
            <span class="switch-label">启用 RAG 检索增强</span>
          </el-form-item>
          <el-button type="primary" :loading="loading" @click="submitQuestion">发送问题</el-button>
        </el-form>
      </div>

      <div class="info-panel answer-panel">
        <div class="answer-head">
          <h2>模型回答</h2>
          <el-tag v-if="response" type="success">
            {{ response.provider }} / {{ response.rag_enabled ? 'RAG' : 'Direct' }}
          </el-tag>
        </div>
        <div class="answer-body">{{ response?.answer || '等待提问…' }}</div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

import { chatWithAI, type AIChatResponse } from '../../api/ai/index'

const question = ref('请根据班级平均分、学科波动和低分学生情况，生成一段教学复盘建议。')
const provider = ref<'auto' | 'kimi' | 'openai' | 'local'>('auto')
const useRag = ref(true)
const loading = ref(false)
const response = ref<AIChatResponse | null>(null)

async function submitQuestion() {
  if (!question.value.trim()) {
    ElMessage.warning('请输入问题')
    return
  }

  loading.value = true
  try {
    response.value = await chatWithAI({
      question: question.value,
      provider: provider.value,
      use_rag: useRag.value,
    })
  } catch (error) {
    ElMessage.error('AI 调用失败，请检查模型配置')
  } finally {
    loading.value = false
  }
}
</script>
