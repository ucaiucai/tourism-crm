<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { showFailToast } from 'vant'

import { fetchMyBookings } from '../../api/booking'
import { useMobileAuthStore } from '../../stores/auth'

const authStore = useMobileAuthStore()
const keyword = ref('')
const list = ref<
  Array<{
    booking_no: string
    scenic_spot_name: string
    ticket_status: string
    ticket_issued_count?: number | null
    travel_date: string
    tourist_count: number
  }>
>([])

function formatTicketStatus(
  value: string,
  ticketIssuedCount?: number | null,
  touristCount?: number,
) {
  if (value === 'partial' && ticketIssuedCount != null && touristCount != null) {
    return `部分出票（${ticketIssuedCount}/${touristCount}）`
  }
  return (
    {
      pending: '待出票',
      partial: '部分出票',
      issued: '已出票',
      failed: '出票失败',
      refunded: '已退票',
    }[value] ?? value
  )
}

async function loadBookings() {
  if (!authStore.isLoggedIn) {
    showFailToast('请先在首页使用演示账号登录')
    return
  }
  try {
    const { data } = await fetchMyBookings({
      keyword: keyword.value || undefined,
    })
    list.value = data.items
  } catch (error) {
    showFailToast('业务单加载失败')
    console.error(error)
  }
}

onMounted(loadBookings)
</script>

<template>
  <div class="mobile-page">
    <van-nav-bar title="我的业务单" left-arrow @click-left="$router.back()" />

    <div class="mobile-section">
      <van-search v-model="keyword" placeholder="搜索姓名/手机号/业务单号" @search="loadBookings" />
    </div>

    <div class="mobile-section">
      <van-cell-group inset>
        <van-cell
          v-for="item in list"
          :key="item.booking_no"
          :title="item.scenic_spot_name"
          :value="formatTicketStatus(item.ticket_status, item.ticket_issued_count, item.tourist_count)"
          :label="`业务单号：${item.booking_no} | 日期：${item.travel_date} | 游客：${item.tourist_count}人`"
        />
      </van-cell-group>
    </div>
  </div>
</template>
