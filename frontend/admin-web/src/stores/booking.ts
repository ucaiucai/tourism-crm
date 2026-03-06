import { defineStore } from 'pinia'
import { ref } from 'vue'

export type BookingSummary = {
  id: number
  booking_no: string
  scenic_spot_name: string
  travel_date: string
  ticket_status: string
  processing_status: string
  owner_name: string
  tourist_count: number
}

export const useBookingStore = defineStore('booking', () => {
  const bookings = ref<BookingSummary[]>([])

  function setBookings(nextBookings: BookingSummary[]) {
    bookings.value = nextBookings
  }

  return {
    bookings,
    setBookings,
  }
})
