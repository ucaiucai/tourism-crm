<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { CircleClose } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import { deleteBooking, fetchBookingDetail, getUploadImageUrl, updateTouristTicket, uploadScreenshot } from '../../api/booking'
import StatusTag from '../../components/StatusTag.vue'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const detail = ref({
  booking_no: '',
  scenic_spot_name: '',
  travel_date: '',
  ticket_status: 'pending',
  processing_status: 'new',
  owner_name: '',
  remark: '',
  tourists: [] as Array<{
    id: number
    name: string
    id_card_no: string
    mobile: string
    vehicle_no?: string
    ticket_status: string
    ticket_screenshots?: string[]
  }>,
  logs: [] as Array<{
    action: string
    operator_name?: string
    created_at: string
    remark?: string
  }>,
})

const ticketDisplay = computed(() => {
  const tourists = detail.value.tourists || []
  const issued = tourists.filter((t) => t.ticket_status === 'issued').length
  const total = tourists.length
  if (issued === 0) return { status: 'pending', text: '待出票', issued: 0, total }
  if (issued === total) return { status: 'issued', text: '已出票', issued, total }
  return { status: 'partial', text: `部分出票（${issued}/${total}）`, issued, total }
})

async function loadDetail() {
  loading.value = true
  try {
    const { data } = await fetchBookingDetail(String(route.params.id))
    detail.value = data
  } catch (error) {
    ElMessage.error('业务单详情加载失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

async function handleTouristTicketChange(
  touristId: number,
  ticketStatus: string,
  ticketScreenshots?: string[] | null,
) {
  try {
    const { data } = await updateTouristTicket(route.params.id, touristId, {
      ticket_status: ticketStatus,
      ticket_screenshots: ticketScreenshots ?? null,
    })
    detail.value = data
  } catch (error) {
    ElMessage.error('更新出票状态失败')
    console.error(error)
  }
}

async function handleUploadSuccess(res: { url?: string; error?: string }, row: { id: number; ticket_status: string; ticket_screenshots?: string[] }) {
  if (res.error) {
    ElMessage.error(res.error)
    return
  }
  if (res.url) {
    const urls = [...(row.ticket_screenshots || []), res.url]
    await handleTouristTicketChange(row.id, row.ticket_status, urls)
  }
}

function handleRemoveScreenshot(row: { id: number; ticket_status: string; ticket_screenshots?: string[] }, index: number) {
  const urls = [...(row.ticket_screenshots || [])]
  urls.splice(index, 1)
  handleTouristTicketChange(row.id, row.ticket_status, urls)
}

async function handleDelete() {
  await ElMessageBox.confirm(
    `确定要删除业务单「${detail.value.booking_no}」吗？删除后不可恢复。`,
    '确认删除',
    {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    },
  )
  try {
    await deleteBooking(route.params.id)
    ElMessage.success('删除成功')
    await router.push('/bookings')
  } catch (error) {
    ElMessage.error('删除失败')
    console.error(error)
  }
}

onMounted(loadDetail)
</script>

<template>
  <div v-loading="loading">
    <div class="page-header">
      <div>
        <h1 class="page-title">业务单详情</h1>
        <p class="page-subtitle">查看游客信息、状态流转日志和负责人处理备注</p>
      </div>
      <div class="header-actions">
        <StatusTag
          :value="ticketDisplay.status"
          type="ticket"
          :ticket-issued-count="ticketDisplay.issued"
          :tourist-count="ticketDisplay.total"
        />
        <StatusTag :value="detail.processing_status" type="processing" class="status-gap" />
        <el-button type="danger" plain @click="handleDelete">删除业务单</el-button>
      </div>
    </div>

    <el-row :gutter="16">
      <el-col :span="15">
        <el-card class="page-card">
          <template #header>基本信息</template>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="业务单号">{{ detail.booking_no }}</el-descriptions-item>
            <el-descriptions-item label="景点">{{ detail.scenic_spot_name }}</el-descriptions-item>
            <el-descriptions-item label="出行日期">{{ detail.travel_date }}</el-descriptions-item>
            <el-descriptions-item label="负责人">{{ detail.owner_name }}</el-descriptions-item>
            <el-descriptions-item label="备注" :span="2">{{ detail.remark || '无' }}</el-descriptions-item>
          </el-descriptions>
        </el-card>

        <el-card class="page-card section-card">
          <template #header>游客明细</template>
          <el-table :data="detail.tourists">
            <el-table-column prop="name" label="姓名" />
            <el-table-column prop="id_card_no" label="身份证号" min-width="180" />
            <el-table-column prop="mobile" label="手机号" />
            <el-table-column prop="vehicle_no" label="车牌号" />
            <el-table-column label="出票状态" width="140">
              <template #default="{ row }">
                <el-select
                  :model-value="row.ticket_status"
                  size="small"
                  @change="(v: string) => handleTouristTicketChange(row.id, v, row.ticket_screenshots)"
                >
                  <el-option label="待出票" value="pending" />
                  <el-option label="已出票" value="issued" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="出票截图" min-width="280">
              <template #default="{ row }">
                <div class="screenshot-cell">
                  <div class="screenshot-previews">
                    <div
                      v-for="(url, idx) in (row.ticket_screenshots || [])"
                      :key="idx"
                      class="screenshot-item"
                    >
                      <el-image
                        :src="getUploadImageUrl(url)"
                        fit="cover"
                        :preview-src-list="(row.ticket_screenshots || []).map((u) => getUploadImageUrl(u))"
                        :initial-index="idx"
                        class="screenshot-thumb"
                      />
                      <el-icon
                        class="screenshot-remove"
                        @click="handleRemoveScreenshot(row, idx)"
                      >
                        <CircleClose />
                      </el-icon>
                    </div>
                  </div>
                  <el-upload
                    :show-file-list="false"
                    :http-request="async (opt) => {
                      const res = await uploadScreenshot(opt.file)
                      handleUploadSuccess(res.data, row)
                    }"
                    accept=".jpg,.jpeg,.png,.gif,.webp"
                  >
                    <el-button type="primary" size="small" plain>上传截图</el-button>
                  </el-upload>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :span="9">
        <el-card class="page-card">
          <template #header>处理日志</template>
          <el-timeline>
            <el-timeline-item
              v-for="item in detail.logs"
              :key="`${item.action}-${item.created_at}`"
              :timestamp="item.created_at"
            >
              <div class="log-title">{{ item.operator_name || '系统' }} - {{ item.action }}</div>
              <div class="log-remark">{{ item.remark || '无备注' }}</div>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<style scoped>
.section-card {
  margin-top: 16px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-gap {
  margin-left: 8px;
}

.log-title {
  font-weight: 600;
}

.log-remark {
  margin-top: 4px;
  color: #6b7280;
}

.screenshot-cell {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  gap: 8px;
}

.screenshot-previews {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.screenshot-item {
  position: relative;
}

.screenshot-thumb {
  width: 64px;
  height: 64px;
  border-radius: 4px;
  cursor: pointer;
}

.screenshot-remove {
  position: absolute;
  top: -6px;
  right: -6px;
  font-size: 18px;
  color: #f56c6c;
  cursor: pointer;
  background: #fff;
  border-radius: 50%;
}
</style>
