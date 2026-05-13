import axios from 'axios'
import {
  clearSession,
  getAccessToken,
  getDeviceId,
  getDeviceName,
  getRefreshToken,
  setSession,
  shouldRefreshAccessToken,
} from '../utils/auth'

export const http = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

const refreshClient = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

let refreshPromise: Promise<string | null> | null = null

type RequestConfigWithRefreshControl = {
  headers?: Record<string, string>
  url?: string
  _retry?: boolean
  skipTokenRefresh?: boolean
}

async function performTokenRefresh() {
  const refreshToken = getRefreshToken()
  if (!refreshToken) {
    clearSession()
    return null
  }

  try {
    const { data } = await refreshClient.post(
      '/auth/refresh',
      {
        refresh_token: refreshToken,
      },
      {
        headers: {
          'X-Device-Id': getDeviceId(),
          'X-Device-Name': getDeviceName(),
        },
      },
    )
    setSession({
      accessToken: data.access_token,
      refreshToken: data.refresh_token,
      accessExpiresAt: data.access_expires_at,
      refreshExpiresAt: data.refresh_expires_at,
      user: data.user,
    })
    return data.access_token as string
  } catch (error) {
    clearSession()
    if (typeof window !== 'undefined' && window.location.pathname !== '/login') {
      window.location.href = '/login'
    }
    return null
  }
}

async function ensureAccessToken() {
  if (!shouldRefreshAccessToken()) {
    return getAccessToken()
  }

  if (!refreshPromise) {
    refreshPromise = performTokenRefresh().finally(() => {
      refreshPromise = null
    })
  }
  return refreshPromise
}

http.interceptors.request.use((config) => {
  const apiKey = localStorage.getItem('score_api_key') || import.meta.env.VITE_API_KEY
  const actor = localStorage.getItem('score_actor') || import.meta.env.VITE_API_ACTOR || 'frontend-user'
  const deviceId = getDeviceId()
  const deviceName = getDeviceName()

  config.headers = config.headers ?? {}
  if (apiKey) {
    config.headers['X-API-Key'] = apiKey
  }
  config.headers['X-Actor'] = actor
  config.headers['X-Device-Id'] = deviceId
  config.headers['X-Device-Name'] = deviceName

  return config
})

http.interceptors.request.use(async (config) => {
  const requestConfig = config as typeof config & RequestConfigWithRefreshControl
  const token = requestConfig.skipTokenRefresh ? getAccessToken() : await ensureAccessToken()
  config.headers = config.headers ?? {}
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

http.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config as RequestConfigWithRefreshControl | undefined
    if (
      error.response?.status === 401 &&
      originalRequest &&
      !originalRequest._retry &&
      !String(originalRequest.url || '').includes('/auth/login') &&
      !String(originalRequest.url || '').includes('/auth/refresh') &&
      !String(originalRequest.url || '').includes('/auth/logout') &&
      !originalRequest.skipTokenRefresh
    ) {
      originalRequest._retry = true
      const token = await ensureAccessToken()
      if (token) {
        originalRequest.headers = originalRequest.headers ?? {}
        originalRequest.headers.Authorization = `Bearer ${token}`
        return http(originalRequest)
      }
    }

    if (error.response?.status === 401) {
      clearSession()
      if (typeof window !== 'undefined' && window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  },
)
