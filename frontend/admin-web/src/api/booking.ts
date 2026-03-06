import request from '../utils/request'

export function fetchBookings(params?: Record<string, string | number | undefined>) {
  return request.get('/bookings', { params })
}

export function fetchBookingDetail(id: string | number) {
  return request.get(`/bookings/${id}`)
}

export function createBooking(payload: Record<string, unknown>) {
  return request.post('/bookings', payload)
}

export function updateBookingStatus(
  id: string | number,
  payload: Record<string, unknown>,
) {
  return request.patch(`/bookings/${id}/status`, payload)
}
