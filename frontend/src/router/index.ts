import { createRouter, createWebHistory } from 'vue-router'
import { clearSession, getUserRole, hasActiveSession } from '../utils/auth'
import { appRoutes } from './routes'

const router = createRouter({
  history: createWebHistory(),
  routes: appRoutes,
})

router.beforeEach((to) => {
  if (to.meta.public) {
    return true
  }

  if (!hasActiveSession()) {
    clearSession()
    return '/login'
  }

  const roles = to.meta.roles as string[] | undefined
  if (roles && !roles.includes(getUserRole())) {
    return '/dashboard'
  }
  return true
})

export default router
