<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'

import { fetchBookingDetail } from '../../api/booking'
import StatusTag from '../../components/StatusTag.vue'

const route = useRoute()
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
    name: string
    id_card_no: string
    mobile: string
    vehicle_no?: string
  }>,
  logs: [] as Array<{
    action: string
    operator_name?: string
    created_at: string
    remark?: string
  }>,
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

onMounted(loadDetail)
</script>

<template>
  <div v-loading="loading">
    <div class="page-header">
      <div>
        <h1 class="page-title">业务单详情</h1>
        <p class="page-subtitle">查看游客信息、状态流转日志和负责人处理备注</p>
      </div>
      <div>
        <StatusTag :value="detail.ticket_status" type="ticket" />
        <StatusTag :value="detail.processing_status" type="processing" class="status-gap" />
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
</style>
