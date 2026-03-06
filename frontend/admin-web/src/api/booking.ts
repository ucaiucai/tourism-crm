import request from '../utils/request'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

export function getUploadImageUrl(path: string): string {
  if (!path) return ''
  if (path.startsWith('http')) return path
  const origin = API_BASE.replace(/\/api\/v1\/?$/, '')
  return path.startsWith('/') ? `${origin}${path}` : `${origin}/api/v1/uploads/${path}`
}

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

export function updateTouristTicket(
  bookingId: string | number,
  touristId: number,
  payload: { ticket_status: string; ticket_screenshots?: string[] | null },
) {
  return request.patch(`/bookings/${bookingId}/tourists/${touristId}/ticket`, payload)
}

export function deleteBooking(id: string | number) {
  return request.delete(`/bookings/${id}`)
}

export function uploadScreenshot(file: File) {
  const formData = new FormData()
  formData.append('file', file)
  return request.post<{ url: string; error?: string }>('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}
