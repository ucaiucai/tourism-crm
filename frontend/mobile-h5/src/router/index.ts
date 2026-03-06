import { createRouter, createWebHistory } from 'vue-router'

import { useMobileAuthStore } from '../stores/auth'
import HomeView from '../views/home/HomeView.vue'
import MyBookingsView from '../views/my-bookings/MyBookingsView.vue'
import QuickEntryView from '../views/quick-entry/QuickEntryView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/home',
    },
    {
      path: '/home',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/quick-entry',
      name: 'quick-entry',
      component: QuickEntryView,
      meta: { requiresAuth: true },
    },
    {
      path: '/my-bookings',
      name: 'my-bookings',
      component: MyBookingsView,
      meta: { requiresAuth: true },
    },
  ],
})

router.beforeEach((to, _from, next) => {
  const authStore = useMobileAuthStore()
  if (to.meta.requiresAuth && !authStore.isLoggedIn) {
    authStore.setPendingRedirect(to.fullPath)
    next({ path: '/home' })
  } else {
    next()
  }
})

export default router
