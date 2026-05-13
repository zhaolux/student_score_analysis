export function getAccessToken() {
  return localStorage.getItem('score_access_token')
}

export function getDeviceId() {
  let deviceId = localStorage.getItem('score_device_id')
  if (!deviceId) {
    deviceId = `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`
    localStorage.setItem('score_device_id', deviceId)
  }
  return deviceId
}

export function getDeviceName() {
  const stored = localStorage.getItem('score_device_name')
  if (stored) {
    return stored
  }
  if (typeof navigator === 'undefined') {
    return 'unknown-device'
  }
  const ua = navigator.userAgent
  if (ua.includes('Mac OS X')) {
    return 'Mac 浏览器'
  }
  if (ua.includes('Windows')) {
    return 'Windows 浏览器'
  }
  if (ua.includes('Android')) {
    return 'Android 设备'
  }
  if (ua.includes('iPhone') || ua.includes('iPad')) {
    return 'iOS 设备'
  }
  return 'Web 设备'
}

export function getRefreshToken() {
  return localStorage.getItem('score_refresh_token')
}

export function getUserRole() {
  return localStorage.getItem('score_user_role') || 'teacher'
}

export function getUserName() {
  return localStorage.getItem('score_user_name') || localStorage.getItem('score_actor') || ''
}

export function isAdmin() {
  return getUserRole() === 'admin'
}

export function getAccessExpiresAt() {
  return localStorage.getItem('score_access_expires_at')
}

export function getRefreshExpiresAt() {
  return localStorage.getItem('score_refresh_expires_at')
}

export function isTimestampValid(value: string | null, skewMs = 0) {
  if (!value) {
    return false
  }
  const timestamp = Date.parse(value)
  if (Number.isNaN(timestamp)) {
    return false
  }
  return timestamp > Date.now() + skewMs
}

export function hasActiveSession() {
  return isTimestampValid(getAccessExpiresAt()) || isTimestampValid(getRefreshExpiresAt())
}

export function shouldRefreshAccessToken() {
  return !!getRefreshToken() && !isTimestampValid(getAccessExpiresAt(), 60_000)
}

export function setSession(payload: {
  accessToken: string
  refreshToken: string
  accessExpiresAt: string
  refreshExpiresAt: string
  user: { username: string; name: string; role: string }
}) {
  localStorage.setItem('score_access_token', payload.accessToken)
  localStorage.setItem('score_refresh_token', payload.refreshToken)
  localStorage.setItem('score_access_expires_at', payload.accessExpiresAt)
  localStorage.setItem('score_refresh_expires_at', payload.refreshExpiresAt)
  localStorage.setItem('score_actor', payload.user.username)
  localStorage.setItem('score_user_role', payload.user.role)
  localStorage.setItem('score_user_name', payload.user.name)
}

export function clearSession() {
  localStorage.removeItem('score_access_token')
  localStorage.removeItem('score_refresh_token')
  localStorage.removeItem('score_access_expires_at')
  localStorage.removeItem('score_refresh_expires_at')
  localStorage.removeItem('score_actor')
  localStorage.removeItem('score_user_role')
  localStorage.removeItem('score_user_name')
}
