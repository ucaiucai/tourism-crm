import request from '../utils/request'

export function fetchMyBookings(params?: Record<string, string | number | undefined>) {
  return request.get('/bookings', { params })
}

export function createQuickEntry(payload: Record<string, unknown>) {
  return request.post('/bookings', payload)
}

export function fetchScenicSpots() {
  return request.get('/scenic-spots')
}
