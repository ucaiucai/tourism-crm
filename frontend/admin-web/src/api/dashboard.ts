import request from '../utils/request'

export function fetchDashboard() {
  return request.get<{
    metrics: {
      today_visitors: number
      pending_ticket_count: number
      processing_count: number
      scenic_spot_count: number
    }
    spot_stats: Array<{ scenic_spot: string; travel_date: string; visitors: number }>
    recent_activities: Array<{ text: string; timestamp: string }>
  }>('/dashboard')
}
