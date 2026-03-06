<script setup lang="ts">
import { computed, ref } from 'vue'
import { showFailToast, showSuccessToast } from 'vant'
import { useRouter } from 'vue-router'

import { demoLogin, fetchCurrentUser } from '../../api/auth'
import { fetchMyBookings } from '../../api/booking'
import { useMobileAuthStore } from '../../stores/auth'

const router = useRouter()
const authStore = useMobileAuthStore()
const loginLoading = ref(false)
const bookingStats = ref([
  { label: '我的业务单', value: 0 },
  { label: '待出票', value: 0 },
  { label: '处理中', value: 0 },
])

const isLoggedIn = computed(() => authStore.isLoggedIn)

async function handleDemoLogin() {
  loginLoading.value = true
  try {
    const loginResponse = await demoLogin()
    authStore.setToken(loginResponse.data.access_token)
    const meResponse = await fetchCurrentUser()
    authStore.setUser(meResponse.data)
    await loadStats()
    showSuccessToast('已进入演示账号')
  } catch (error) {
    showFailToast('演示登录失败')
    console.error(error)
  } finally {
    loginLoading.value = false
  }
}

async function loadStats() {
  if (!authStore.isLoggedIn) {
    return
  }
  try {
    const { data } = await fetchMyBookings()
    bookingStats.value = [
      { label: '我的业务单', value: data.total },
      {
        label: '待出票',
        value: data.items.filter((item: { ticket_status: string }) => item.ticket_status === 'pending').length,
      },
      {
        label: '处理中',
        value: data.items.filter((item: { processing_status: string }) => item.processing_status === 'processing').length,
      },
    ]
  } catch (error) {
    console.error(error)
  }
}

function handleLogout() {
  authStore.logout()
  bookingStats.value = [
    { label: '我的业务单', value: 0 },
    { label: '待出票', value: 0 },
    { label: '处理中', value: 0 },
  ]
}

if (authStore.isLoggedIn) {
  void loadStats()
}
</script>

<template>
  <div class="mobile-page">
    <van-nav-bar title="移动录入端" />

    <div class="mobile-section user-card">
      <div class="user-name">{{ authStore.userName }}</div>
      <div class="user-tip">可随时录入游客、查看我的业务单并更新处理状态</div>
      <van-button
        v-if="!isLoggedIn"
        :loading="loginLoading"
        size="small"
        type="primary"
        class="demo-login"
        @click="handleDemoLogin"
      >
        使用演示账号登录
      </van-button>
      <van-button v-else size="small" plain class="demo-login" @click="handleLogout">
        退出
      </van-button>
    </div>

    <div class="mobile-section stats-grid">
      <div v-for="item in bookingStats" :key="item.label" class="stat-item">
        <div class="stat-value">{{ item.value }}</div>
        <div class="stat-label">{{ item.label }}</div>
      </div>
    </div>

    <div class="mobile-section">
      <van-cell title="快捷录入" label="快速新增游客业务单" is-link @click="router.push('/quick-entry')" />
      <van-cell title="我的业务单" label="查看本人负责的业务单" is-link @click="router.push('/my-bookings')" />
    </div>
  </div>
</template>

<style scoped>
.user-card {
  padding: 20px 16px;
}

.user-name {
  font-size: 22px;
  font-weight: 700;
}

.user-tip {
  margin-top: 6px;
  color: #6b7280;
  font-size: 14px;
}

.demo-login {
  margin-top: 12px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
}

.stat-item {
  padding: 20px 8px;
  text-align: center;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
}

.stat-label {
  margin-top: 4px;
  font-size: 13px;
  color: #6b7280;
}
</style>
