import { http } from '../http'

export interface UserInfo {
  username: string
  name: string
  email: string | null
  role: string
}

export interface LoginResponse {
  access_token: string
  refresh_token: string
  token_type: string
  access_expires_at: string
  refresh_expires_at: string
  user: UserInfo
}

export interface CreateUserPayload {
  username: string
  password: string
  name: string
  email?: string
  role: 'admin' | 'teacher'
}

export interface SessionListItem {
  session_id: string
  username: string
  name: string
  role: string
  created_at: string
  last_seen_at: string
  access_expires_at: string
  refresh_expires_at: string
  current: boolean
}

export async function login(username: string, password: string) {
  const { data } = await http.post<LoginResponse>('/auth/login', { username, password })
  return data
}

export async function fetchMe() {
  const { data } = await http.get<UserInfo>('/auth/me')
  return data
}

export async function refreshToken(refreshToken: string) {
  const { data } = await http.post<LoginResponse>('/auth/refresh', {
    refresh_token: refreshToken,
  })
  return data
}

export async function logout(refreshToken?: string | null) {
  const { data } = await http.post<{ message: string }>(
    '/auth/logout',
    {
      refresh_token: refreshToken || undefined,
    },
    { skipTokenRefresh: true } as never,
  )
  return data
}

export async function fetchUsers() {
  const { data } = await http.get<UserInfo[]>('/auth/users')
  return data
}

export async function fetchMySessions() {
  const { data } = await http.get<SessionListItem[]>('/auth/sessions/me')
  return data
}

export async function fetchUserSessions(username: string) {
  const { data } = await http.get<SessionListItem[]>(`/auth/users/${username}/sessions`)
  return data
}

export async function revokeUserSession(username: string, sessionId: string) {
  const { data } = await http.post<{ message: string }>(`/auth/users/${username}/sessions/${sessionId}/revoke`)
  return data
}

export async function createUser(payload: CreateUserPayload) {
  const { data } = await http.post<UserInfo>('/auth/users', payload)
  return data
}

export async function resetUserPassword(username: string, newPassword: string) {
  const { data } = await http.post<{ message: string }>(`/auth/users/${username}/reset-password`, {
    new_password: newPassword,
  })
  return data
}

export async function changePassword(currentPassword: string, newPassword: string) {
  const { data } = await http.post<{ message: string }>('/auth/change-password', {
    current_password: currentPassword,
    new_password: newPassword,
  })
  return data
}
