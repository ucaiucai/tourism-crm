import request from '../utils/request'

export function fetchUsers() {
  return request.get('/users')
}

export function createUser(payload: Record<string, unknown>) {
  return request.post('/users', payload)
}

export function updateUser(id: number, payload: Record<string, unknown>) {
  return request.put(`/users/${id}`, payload)
}

export function deleteUser(id: number) {
  return request.delete(`/users/${id}`)
}

export function fetchRoles() {
  return request.get<Array<{ label: string; value: string }>>('/dicts/roles')
}
