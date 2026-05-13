<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">User Center</p>
        <h1>用户与密码管理</h1>
      </div>
      <el-button type="primary" :loading="loading" @click="loadUsers">刷新用户</el-button>
    </div>

    <div class="panel-grid analysis-layout">
      <div class="info-panel">
        <h2>新增用户</h2>
        <el-form label-position="top">
          <el-form-item label="用户名">
            <el-input v-model="createForm.username" />
          </el-form-item>
          <el-form-item label="姓名">
            <el-input v-model="createForm.name" />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model="createForm.email" />
          </el-form-item>
          <el-form-item label="角色">
            <el-select v-model="createForm.role" style="width: 100%">
              <el-option label="教师" value="teacher" />
              <el-option label="管理员" value="admin" />
            </el-select>
          </el-form-item>
          <el-form-item label="初始密码">
            <el-input v-model="createForm.password" type="password" show-password />
          </el-form-item>
          <el-button type="success" @click="submitCreateUser">创建用户</el-button>
        </el-form>
      </div>

      <div class="info-panel">
        <h2>修改我的密码</h2>
        <el-form label-position="top">
          <el-form-item label="当前密码">
            <el-input v-model="passwordForm.currentPassword" type="password" show-password />
          </el-form-item>
          <el-form-item label="新密码">
            <el-input v-model="passwordForm.newPassword" type="password" show-password />
          </el-form-item>
          <el-button type="warning" @click="submitChangePassword">更新密码</el-button>
        </el-form>
      </div>
    </div>

    <div class="info-panel">
      <h2>用户列表</h2>
      <el-table :data="users" border style="width: 100%">
        <el-table-column prop="username" label="用户名" min-width="140" />
        <el-table-column prop="name" label="姓名" min-width="140" />
        <el-table-column prop="email" label="邮箱" min-width="220" />
        <el-table-column prop="role" label="角色" min-width="120" />
        <el-table-column label="重置密码" min-width="220">
          <template #default="{ row }">
            <div class="action-row">
              <el-input v-model="resetPasswords[row.username]" type="password" show-password placeholder="新密码" />
              <el-button type="primary" @click="submitResetPassword(row.username)">提交</el-button>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="会话" min-width="140">
          <template #default="{ row }">
            <el-button type="info" plain @click="openSessionDialog(row.username)">查看会话</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <div class="info-panel">
      <h2>当前活跃会话</h2>
      <el-table :data="mySessions" border style="width: 100%">
        <el-table-column prop="device_name" label="设备" min-width="140" />
        <el-table-column prop="ip_address" label="IP" min-width="140" />
        <el-table-column prop="session_id" label="会话 ID" min-width="220" />
        <el-table-column prop="created_at" label="创建时间" min-width="180" />
        <el-table-column prop="last_seen_at" label="最近活跃" min-width="180" />
        <el-table-column prop="access_expires_at" label="访问令牌过期" min-width="180" />
        <el-table-column label="当前设备" min-width="120">
          <template #default="{ row }">
            <el-tag :type="row.current ? 'success' : 'info'">{{ row.current ? '当前' : '历史' }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="sessionDialogVisible" title="用户会话" width="960px">
      <div class="page-header">
        <div>
          <p class="eyebrow">Session Control</p>
          <h2>{{ sessionDialogUser || '未选择用户' }}</h2>
        </div>
        <el-button type="primary" :loading="sessionLoading" @click="reloadSessionDialog">刷新会话</el-button>
      </div>
      <el-table :data="selectedUserSessions" border style="width: 100%">
        <el-table-column prop="device_name" label="设备" min-width="140" />
        <el-table-column prop="ip_address" label="IP" min-width="140" />
        <el-table-column prop="session_id" label="会话 ID" min-width="220" />
        <el-table-column prop="created_at" label="创建时间" min-width="180" />
        <el-table-column prop="last_seen_at" label="最近活跃" min-width="180" />
        <el-table-column prop="refresh_expires_at" label="刷新令牌过期" min-width="180" />
        <el-table-column label="操作" min-width="120">
          <template #default="{ row }">
            <el-button type="danger" plain @click="submitRevokeSession(row.session_id)">踢出会话</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </section>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

import {
  changePassword,
  createUser,
  fetchMySessions,
  fetchUserSessions,
  fetchUsers,
  resetUserPassword,
  revokeUserSession,
  type SessionListItem,
  type UserInfo,
} from '../../api/auth/index'
import { clearSession } from '../../utils/auth'

const router = useRouter()
const loading = ref(false)
const users = ref<UserInfo[]>([])
const mySessions = ref<SessionListItem[]>([])
const selectedUserSessions = ref<SessionListItem[]>([])
const sessionDialogVisible = ref(false)
const sessionDialogUser = ref('')
const sessionLoading = ref(false)
const resetPasswords = reactive<Record<string, string>>({})

const createForm = reactive({
  username: '',
  name: '',
  email: '',
  role: 'teacher' as 'admin' | 'teacher',
  password: '',
})

const passwordForm = reactive({
  currentPassword: '',
  newPassword: '',
})

function resolveErrorMessage(error: unknown, fallback: string) {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail
    if (typeof detail === 'string' && detail) {
      return detail
    }
  }
  return fallback
}

async function loadUsers() {
  loading.value = true
  try {
    const [userRows, sessionRows] = await Promise.all([fetchUsers(), fetchMySessions()])
    users.value = userRows
    mySessions.value = sessionRows
  } catch (error) {
    ElMessage.error(resolveErrorMessage(error, '加载用户失败'))
  } finally {
    loading.value = false
  }
}

async function openSessionDialog(username: string) {
  sessionDialogUser.value = username
  sessionDialogVisible.value = true
  await reloadSessionDialog()
}

async function reloadSessionDialog() {
  if (!sessionDialogUser.value) {
    return
  }
  sessionLoading.value = true
  try {
    selectedUserSessions.value = await fetchUserSessions(sessionDialogUser.value)
  } catch (error) {
    ElMessage.error(resolveErrorMessage(error, '加载会话失败'))
  } finally {
    sessionLoading.value = false
  }
}

async function submitCreateUser() {
  try {
    await createUser(createForm)
    ElMessage.success('用户已创建')
    createForm.username = ''
    createForm.name = ''
    createForm.email = ''
    createForm.role = 'teacher'
    createForm.password = ''
    await loadUsers()
  } catch (error) {
    ElMessage.error(resolveErrorMessage(error, '创建用户失败'))
  }
}

async function submitRevokeSession(sessionId: string) {
  if (!sessionDialogUser.value) {
    return
  }
  try {
    await revokeUserSession(sessionDialogUser.value, sessionId)
    ElMessage.success('会话已踢出')
    await reloadSessionDialog()
    await loadUsers()
  } catch (error) {
    ElMessage.error(resolveErrorMessage(error, '踢出会话失败'))
  }
}

async function submitResetPassword(username: string) {
  const newPassword = resetPasswords[username]
  if (!newPassword) {
    ElMessage.warning('请输入新密码')
    return
  }
  try {
    await resetUserPassword(username, newPassword)
    ElMessage.success(`已重置 ${username} 的密码`)
    resetPasswords[username] = ''
  } catch (error) {
    ElMessage.error(resolveErrorMessage(error, '重置密码失败'))
  }
}

async function submitChangePassword() {
  try {
    await changePassword(passwordForm.currentPassword, passwordForm.newPassword)
    ElMessage.success('密码已更新，请重新登录')
    passwordForm.currentPassword = ''
    passwordForm.newPassword = ''
    clearSession()
    void router.push('/login')
  } catch (error) {
    ElMessage.error(resolveErrorMessage(error, '修改密码失败'))
  }
}

onMounted(() => {
  void loadUsers()
})
</script>
