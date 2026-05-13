import type { RouteRecordRaw } from 'vue-router'

export const appRoutes: RouteRecordRaw[] = [
  { path: '/', redirect: '/dashboard' },
  {
    path: '/login',
    component: () => import('../views/auth/LoginView.vue'),
    meta: { public: true, layout: 'auth' },
  },
  {
    path: '/dashboard',
    component: () => import('../views/dashboard/DashboardView.vue'),
    meta: { layout: 'main' },
  },
  {
    path: '/analysis',
    component: () => import('../views/scores/ScoreAnalysisView.vue'),
    meta: { layout: 'main' },
  },
  {
    path: '/trends',
    component: () => import('../views/scores/MultiExamTrendView.vue'),
    meta: { layout: 'main' },
  },
  {
    path: '/trend-batches',
    component: () => import('../views/scores/MultiExamBatchCenterView.vue'),
    meta: { layout: 'main' },
  },
  {
    path: '/ai',
    component: () => import('../views/ai/AIWorkbenchView.vue'),
    meta: { layout: 'main' },
  },
  {
    path: '/batches',
    component: () => import('../views/scores/BatchCenterView.vue'),
    meta: { layout: 'main' },
  },
  {
    path: '/tasks',
    component: () => import('../views/scores/TaskCenterView.vue'),
    meta: { layout: 'main' },
  },
  {
    path: '/audit',
    component: () => import('../views/admin/AuditCenterView.vue'),
    meta: { roles: ['admin'], layout: 'main' },
  },
  {
    path: '/users',
    component: () => import('../views/admin/UserCenterView.vue'),
    meta: { roles: ['admin'], layout: 'main' },
  },
]
