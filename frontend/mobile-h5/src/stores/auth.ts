import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

export const useMobileAuthStore = defineStore('mobile-auth', () => {
  const token = ref(localStorage.getItem('mobile_access_token') ?? '')
  const user = ref<{ id: number; real_name: string; username: string; roles: string[] } | null>(
    localStorage.getItem('mobile_user')
      ? JSON.parse(localStorage.getItem('mobile_user') as string)
      : null,
  )

  const isLoggedIn = computed(() => Boolean(token.value))
  const userName = computed(() => user.value?.real_name ?? '未登录')

  function setToken(nextToken: string) {
    token.value = nextToken
    localStorage.setItem('mobile_access_token', nextToken)
  }

  function setUser(nextUser: { id: number; real_name: string; username: string; roles: string[] } | null) {
    user.value = nextUser
    if (nextUser) {
      localStorage.setItem('mobile_user', JSON.stringify(nextUser))
    } else {
      localStorage.removeItem('mobile_user')
    }
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('mobile_access_token')
    localStorage.removeItem('mobile_user')
  }

  const pendingRedirect = ref<string | null>(null)

  function setPendingRedirect(path: string | null) {
    pendingRedirect.value = path
  }

  return {
    token,
    user,
    userName,
    isLoggedIn,
    setToken,
    setUser,
    logout,
    pendingRedirect,
    setPendingRedirect,
  }
})
