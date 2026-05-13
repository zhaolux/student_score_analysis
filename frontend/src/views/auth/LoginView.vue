<template>
  <section class="login-shell">
    <div class="login-card">
      <p class="eyebrow">Score OS</p>
      <h1>系统登录</h1>
      <p class="hero-copy">使用教师或管理员账号进入分析平台。</p>

      <el-form label-position="top" @submit.prevent>
        <el-form-item label="用户名">
          <el-input v-model="username" placeholder="admin / teacher" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="password" type="password" show-password placeholder="请输入密码" />
        </el-form-item>
        <el-button type="primary" :loading="loading" style="width: 100%" @click="submitLogin">登录</el-button>
      </el-form>

      <div class="answer-body">
        测试账号：
        <br />
        `admin / admin123`
        <br />
        `teacher / teacher123`
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

import { login } from '../../api/auth/index'
import { clearSession, setSession } from '../../utils/auth'

const router = useRouter()
const username = ref('admin')
const password = ref('admin123')
const loading = ref(false)

async function submitLogin() {
  loading.value = true
  try {
    clearSession()
    const data = await login(username.value, password.value)
    setSession({
      accessToken: data.access_token,
      refreshToken: data.refresh_token,
      accessExpiresAt: data.access_expires_at,
      refreshExpiresAt: data.refresh_expires_at,
      user: data.user,
    })
    ElMessage.success('登录成功')
    void router.push('/dashboard')
  } catch (error) {
    if (axios.isAxiosError(error) && typeof error.response?.data?.detail === 'string') {
      ElMessage.error(error.response.data.detail)
    } else {
      ElMessage.error('登录失败')
    }
  } finally {
    loading.value = false
  }
}
</script>
