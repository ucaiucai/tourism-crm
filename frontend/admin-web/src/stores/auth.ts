import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

type AuthUser = {
  id: number
  username: string
  real_name: string
  phone?: string
  roles: string[]
}

export const useAuthStore = defineStore('auth', () => {
  const accessToken = ref<string>(localStorage.getItem('admin_access_token') ?? '')
  const refreshToken = ref<string>(localStorage.getItem('admin_refresh_token') ?? '')
  const user = ref<AuthUser | null>(
    localStorage.getItem('admin_user')
      ? JSON.parse(localStorage.getItem('admin_user') as string)
      : null,
  )

  const isLoggedIn = computed(() => Boolean(accessToken.value))

  function setTokens(nextAccessToken: string, nextRefreshToken: string) {
    accessToken.value = nextAccessToken
    refreshToken.value = nextRefreshToken
    localStorage.setItem('admin_access_token', nextAccessToken)
    localStorage.setItem('admin_refresh_token', nextRefreshToken)
  }

  function setUser(nextUser: AuthUser | null) {
    user.value = nextUser
    if (nextUser) {
      localStorage.setItem('admin_user', JSON.stringify(nextUser))
    } else {
      localStorage.removeItem('admin_user')
    }
  }

  function logout() {
    accessToken.value = ''
    refreshToken.value = ''
    user.value = null
    localStorage.removeItem('admin_access_token')
    localStorage.removeItem('admin_refresh_token')
    localStorage.removeItem('admin_user')
  }

  return {
    accessToken,
    refreshToken,
    user,
    isLoggedIn,
    setTokens,
    setUser,
    logout,
  }
})
