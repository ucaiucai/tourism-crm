<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const menus = [
  { path: '/dashboard', label: '运营看板' },
  { path: '/bookings', label: '业务单管理' },
  { path: '/scenic-spots', label: '景点管理' },
  { path: '/users', label: '用户管理' },
]

const activeMenu = computed(() => route.path)

function logout() {
  authStore.logout()
  router.push('/login')
}
</script>

<template>
  <el-container class="layout-shell">
    <el-aside width="220px" class="layout-aside">
      <div class="brand">旅游游客管理平台</div>
      <el-menu :default-active="activeMenu" router>
        <el-menu-item
          v-for="menu in menus"
          :key="menu.path"
          :index="menu.path"
        >
          {{ menu.label }}
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="layout-header">
        <div>
          <div class="header-title">游客管理平台</div>
          <div class="header-desc">支持后台录入、移动端录入、状态流转与负责人跟进</div>
        </div>
        <div class="header-user">
          <span>{{ authStore.user?.real_name ?? '未登录' }}</span>
          <el-button text @click="logout">退出</el-button>
        </div>
      </el-header>
      <el-main class="layout-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<style scoped>
.layout-shell {
  min-height: 100vh;
}

.layout-aside {
  background: #0f172a;
  color: #fff;
}

.brand {
  padding: 24px 20px;
  font-size: 18px;
  font-weight: 700;
}

.layout-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 24px;
  background: #fff;
  border-bottom: 1px solid #e5e7eb;
}

.header-title {
  font-size: 18px;
  font-weight: 700;
}

.header-desc {
  font-size: 13px;
  color: #6b7280;
}

.header-user {
  display: flex;
  align-items: center;
  gap: 12px;
}

.layout-main {
  padding: 24px;
}
</style>
