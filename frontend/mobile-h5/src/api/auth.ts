import request from '../utils/request'

export function demoLogin() {
  return request.post('/auth/login', {
    username: 'sales_li',
    password: '123456',
  })
}

export function fetchCurrentUser() {
  return request.get('/auth/me')
}

export function login(payload: Record<string, unknown>) {
  return request.post('/auth/login', payload)
}
