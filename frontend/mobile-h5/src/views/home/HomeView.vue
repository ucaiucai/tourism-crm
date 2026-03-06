<script setup lang="ts">
import { computed, ref } from 'vue'
import { showFailToast, showSuccessToast } from 'vant'
import { useRouter } from 'vue-router'

import { fetchCurrentUser, login } from '../../api/auth'
import { fetchMyBookings } from '../../api/booking'
import { useMobileAuthStore } from '../../stores/auth'

const router = useRouter()
const authStore = useMobileAuthStore()
const loginLoading = ref(false)
const showLoginPopup = ref(false)
const loginForm = ref({ username: '', password: '' })
const bookingStats = ref([
  { label: '我的业务单', value: 0 },
  { label: '待出票', value: 0 },
  { label: '处理中', value: 0 },
])

const isLoggedIn = computed(() => authStore.isLoggedIn)

function fillDemoAccount() {
  loginForm.value = { username: 'sales_li', password: '123456' }
  showSuccessToast('已填入演示账号')
}

async function handleLogin() {
  const { username, password } = loginForm.value
  if (!username.trim() || !password.trim()) {
    showFailToast('请输入用户名和密码')
    return
  }
  loginLoading.value = true
  try {
    const loginResponse = await login({ username: username.trim(), password })
    authStore.setToken(loginResponse.data.access_token)
    const meResponse = await fetchCurrentUser()
    authStore.setUser(meResponse.data)
    await loadStats()
    showSuccessToast('登录成功')
    showLoginPopup.value = false
    loginForm.value = { username: '', password: '' }
    const redirect = authStore.pendingRedirect
    if (redirect) {
      authStore.setPendingRedirect(null)
      await router.push(redirect)
    }
  } catch (error) {
    showFailToast('登录失败，请检查用户名和密码')
    console.error(error)
  } finally {
    loginLoading.value = false
  }
}

function openLoginPopup(redirect?: string) {
  if (redirect) authStore.setPendingRedirect(redirect)
  showLoginPopup.value = true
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

function goToQuickEntry() {
  if (authStore.isLoggedIn) {
    router.push('/quick-entry')
  } else {
    openLoginPopup('/quick-entry')
  }
}

function goToMyBookings() {
  if (authStore.isLoggedIn) {
    router.push('/my-bookings')
  } else {
    openLoginPopup('/my-bookings')
  }
}

if (authStore.isLoggedIn) {
  void loadStats()
} else if (authStore.pendingRedirect) {
  showLoginPopup.value = true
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
        size="small"
        type="primary"
        class="demo-login"
        @click="openLoginPopup()"
      >
        登录
      </van-button>
      <van-button v-else size="small" plain class="demo-login" @click="handleLogout">
        退出
      </van-button>
    </div>

    <van-popup v-model:show="showLoginPopup" position="bottom" round :style="{ padding: '24px 16px 32px' }">
      <div class="login-popup">
        <h3 class="login-title">账号登录</h3>
        <van-cell-group inset>
          <van-field
            v-model="loginForm.username"
            label="用户名"
            placeholder="请输入用户名"
            clearable
          />
          <van-field
            v-model="loginForm.password"
            type="password"
            label="密码"
            placeholder="请输入密码"
            clearable
          />
        </van-cell-group>
        <van-button
          block
          type="primary"
          :loading="loginLoading"
          class="login-btn"
          @click="handleLogin"
        >
          登录
        </van-button>
        <van-button block plain size="small" class="demo-fill-btn" @click="fillDemoAccount">
          使用演示账号
        </van-button>
      </div>
    </van-popup>

    <div class="mobile-section stats-grid">
      <div v-for="item in bookingStats" :key="item.label" class="stat-item">
        <div class="stat-value">{{ item.value }}</div>
        <div class="stat-label">{{ item.label }}</div>
      </div>
    </div>

    <div class="mobile-section">
      <van-cell title="快捷录入" label="快速新增游客业务单" is-link @click="goToQuickEntry" />
      <van-cell title="我的业务单" label="查看本人负责的业务单" is-link @click="goToMyBookings" />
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

.login-popup {
  padding: 8px 0;
}

.login-title {
  margin: 0 0 20px;
  font-size: 18px;
  font-weight: 600;
  text-align: center;
}

.login-btn {
  margin-top: 16px;
}

.demo-fill-btn {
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
