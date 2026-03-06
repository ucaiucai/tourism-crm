import request from '../utils/request'

export type LoginPayload = {
  username: string
  password: string
}

export function login(payload: LoginPayload) {
  return request.post('/auth/login', payload)
}

export function fetchCurrentUser() {
  return request.get('/auth/me')
}
