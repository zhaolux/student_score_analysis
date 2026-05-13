<template>
  <aside class="app-sidebar">
    <div class="brand">
      <div class="brand-mark">S</div>
      <div>
        <div class="brand-title">Score OS</div>
        <div class="brand-subtitle">{{ userName || '教学分析平台' }}</div>
      </div>
    </div>

    <nav class="nav-list">
      <RouterLink to="/dashboard" class="nav-link">总览驾驶舱</RouterLink>
      <RouterLink to="/analysis" class="nav-link">成绩分析</RouterLink>
      <RouterLink to="/trends" class="nav-link">趋势分析</RouterLink>
      <RouterLink to="/trend-batches" class="nav-link">趋势批次</RouterLink>
      <RouterLink to="/batches" class="nav-link">批次中心</RouterLink>
      <RouterLink to="/tasks" class="nav-link">任务中心</RouterLink>
      <RouterLink v-if="admin" to="/users" class="nav-link">用户中心</RouterLink>
      <RouterLink v-if="admin" to="/audit" class="nav-link">审计中心</RouterLink>
      <RouterLink to="/ai" class="nav-link">AI 工作台</RouterLink>
      <a href="#" class="nav-link" @click.prevent="logout">退出登录</a>
    </nav>
  </aside>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import { RouterLink } from 'vue-router'
import { useRouter } from 'vue-router'
import { logout as logoutApi } from '../api/auth/index'
import { clearSession, getRefreshToken, getUserName, isAdmin } from '../utils/auth'

const router = useRouter()
const admin = computed(() => isAdmin())
const userName = computed(() => getUserName())

async function logout() {
  try {
    await logoutApi(getRefreshToken())
  } catch (error) {
    if (axios.isAxiosError(error) && error.response?.status !== 401) {
      ElMessage.warning('服务端退出登录失败，已清理本地会话')
    }
  } finally {
    clearSession()
    void router.push('/login')
  }
}
</script>
