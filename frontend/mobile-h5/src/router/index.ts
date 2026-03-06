import { createRouter, createWebHistory } from 'vue-router'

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
    },
    {
      path: '/my-bookings',
      name: 'my-bookings',
      component: MyBookingsView,
    },
  ],
})

export default router
