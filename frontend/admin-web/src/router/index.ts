import { createRouter, createWebHistory } from 'vue-router'

import AdminLayout from '../layouts/AdminLayout.vue'
import BookingCreateView from '../views/bookings/BookingCreateView.vue'
import BookingDetailView from '../views/bookings/BookingDetailView.vue'
import BookingListView from '../views/bookings/BookingListView.vue'
import DashboardView from '../views/dashboard/DashboardView.vue'
import LoginView from '../views/login/LoginView.vue'
import ScenicSpotListView from '../views/scenic-spots/ScenicSpotListView.vue'
import UserListView from '../views/users/UserListView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView,
    },
    {
      path: '/',
      component: AdminLayout,
      children: [
        {
          path: '',
          redirect: '/dashboard',
        },
        {
          path: '/dashboard',
          name: 'dashboard',
          component: DashboardView,
        },
        {
          path: '/bookings',
          name: 'bookings',
          component: BookingListView,
        },
        {
          path: '/bookings/create',
          name: 'booking-create',
          component: BookingCreateView,
        },
        {
          path: '/bookings/:id',
          name: 'booking-detail',
          component: BookingDetailView,
        },
        {
          path: '/scenic-spots',
          name: 'scenic-spots',
          component: ScenicSpotListView,
        },
        {
          path: '/users',
          name: 'users',
          component: UserListView,
        },
      ],
    },
  ],
})

router.beforeEach((to) => {
  const token = localStorage.getItem('admin_access_token')
  if (to.path !== '/login' && !token) {
    return '/login'
  }
  if (to.path === '/login' && token) {
    return '/dashboard'
  }
  return true
})

export default router
