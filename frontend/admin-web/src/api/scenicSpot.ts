import request from '../utils/request'

export function fetchScenicSpots() {
  return request.get('/scenic-spots')
}

export function createScenicSpot(payload: Record<string, unknown>) {
  return request.post('/scenic-spots', payload)
}
