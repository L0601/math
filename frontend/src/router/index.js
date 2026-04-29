/**
 * Vue Router 配置
 */
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/HomeView.vue'),
    meta: { title: '首页' }
  },
  {
    path: '/list',
    name: 'List',
    component: () => import('../views/ListView.vue'),
    meta: { title: '数学家列表' }
  },
  {
    path: '/mathematician/:id',
    name: 'Detail',
    component: () => import('../views/DetailView.vue'),
    meta: { title: '数学家详情' }
  },
  {
    path: '/timeline',
    name: 'Timeline',
    component: () => import('../views/TimelineView.vue'),
    meta: { title: '时光长河' }
  },
  {
    path: '/stats',
    name: 'Stats',
    component: () => import('../views/StatsView.vue'),
    meta: { title: '数据统计' }
  },
  {
    path: '/ai-chat',
    name: 'AIChat',
    component: () => import('../views/AIChatView.vue'),
    meta: { title: 'AI助手' }
  },
  {
    path: '/countries',
    name: 'Countries',
    component: () => import('../views/CountryDetailView.vue'),
    meta: { title: '国家分布' }
  },
  {
    path: '/universities',
    name: 'Universities',
    component: () => import('../views/UniversityDetailView.vue'),
    meta: { title: '大学分布' }
  },
  {
    path: '/research-areas',
    name: 'ResearchAreas',
    component: () => import('../views/ResearchAreaDetailView.vue'),
    meta: { title: '研究领域分布' }
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// 路由守卫：设置页面标题
router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - Math-Chronicle` : 'Math-Chronicle'
  next()
})

export default router
