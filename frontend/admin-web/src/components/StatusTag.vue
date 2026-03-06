<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  value: string
  type: 'ticket' | 'processing'
  ticketIssuedCount?: number | null
  touristCount?: number
}>()

const text = computed(() => {
  if (props.type === 'ticket') {
    if (props.value === 'partial' && props.ticketIssuedCount != null && props.touristCount != null) {
      return `部分出票（${props.ticketIssuedCount}/${props.touristCount}）`
    }
    return (
      {
        pending: '待出票',
        partial: '部分出票',
        issued: '已出票',
        failed: '出票失败',
        refunded: '已退票',
      }[props.value] ?? props.value
    )
  }

  return (
    {
      new: '新建',
      processing: '处理中',
      waiting_confirm: '待确认',
      done: '已完成',
      closed: '已关闭',
    }[props.value] ?? props.value
  )
})

const tagType = computed(() => {
  if (props.value === 'issued' || props.value === 'done') return 'success'
  if (props.value === 'partial') return 'warning'
  if (props.value === 'failed' || props.value === 'closed') return 'danger'
  if (props.value === 'processing' || props.value === 'waiting_confirm') return 'warning'
  return 'info'
})
</script>

<template>
  <el-tag :type="tagType" round>{{ text }}</el-tag>
</template>
