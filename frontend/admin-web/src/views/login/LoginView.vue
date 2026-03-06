<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import { fetchCurrentUser, login } from '../../api/auth'
import { useAuthStore } from '../../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const form = reactive({
  username: 'admin',
  password: '123456',
})
const loading = ref(false)

async function handleLogin() {
  loading.value = true
  try {
    const { data } = await login(form)
    authStore.setTokens(data.access_token, data.refresh_token)

    const meResponse = await fetchCurrentUser()
    authStore.setUser(meResponse.data)
    ElMessage.success('登录成功')
    await router.push('/dashboard')
  } catch (error) {
    authStore.logout()
    ElMessage.error('登录失败，请检查演示数据是否已初始化')
    console.error(error)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <el-card class="login-card">
      <template #header>
        <div>
          <h1 class="page-title">游客管理平台</h1>
          <p class="page-subtitle">适用于旅游服务公司客户录入、出票跟踪和负责人协同</p>
        </div>
      </template>
      <el-alert
        title="演示账号：admin / 123456"
        type="info"
        show-icon
        :closable="false"
        class="demo-alert"
      />
      <el-form label-position="top">
        <el-form-item label="账号">
          <el-input v-model="form.username" placeholder="请输入账号" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input
            v-model="form.password"
            type="password"
            show-password
            placeholder="请输入密码"
          />
        </el-form-item>
        <el-button :loading="loading" type="primary" class="login-button" @click="handleLogin">
          登录
        </el-button>
      </el-form>
    </el-card>
  </div>
</template>

<style scoped>
.login-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #eff6ff, #f5f7fa);
}

.login-card {
  width: 420px;
}

.demo-alert {
  margin-bottom: 16px;
}

.login-button {
  width: 100%;
}
</style>
