export const ticketStatusMap: Record<string, string> = {
  pending: '待出票',
  issued: '已出票',
  failed: '出票失败',
  refunded: '已退票',
}

export const processingStatusMap: Record<string, string> = {
  new: '新建',
  processing: '处理中',
  waiting_confirm: '待确认',
  done: '已完成',
  closed: '已关闭',
}
