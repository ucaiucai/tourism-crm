import request from '../utils/request'

export function fetchUsers() {
  return request.get('/users')
}

export function createUser(payload: Record<string, unknown>) {
  return request.post('/users', payload)
}
