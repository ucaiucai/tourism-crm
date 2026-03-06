<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'

import { deleteBooking, fetchBookings } from '../../api/booking'
import { fetchScenicSpots } from '../../api/scenicSpot'
import { fetchUsers } from '../../api/user'
import SearchFilter from '../../components/SearchFilter.vue'
import StatusTag from '../../components/StatusTag.vue'

const router = useRouter()
const loading = ref(false)
const scenicSpots = ref<{ id: number; name: string }[]>([])
const users = ref<{ id: number; real_name: string }[]>([])
const tableData = ref<
  Array<{
    id: number
    booking_no: string
    scenic_spot_name: string
    travel_date: string
    ticket_status: string
    ticket_issued_count?: number | null
    processing_status: string
    owner_name: string
    created_by_name?: string | null
    tourist_count: number
    tourists?: Array<{ name: string; id_card_no: string }>
  }>
>([])

const filters = reactive({
  scenic_spot_id: '',
  owner_user_id: '',
  created_by_user_id: '',
  travelDate: '',
  ticketStatus: '',
  processingStatus: '',
  keyword: '',
})

async function loadScenicSpots() {
  const { data } = await fetchScenicSpots()
  scenicSpots.value = data
}

async function loadUsers() {
  const { data } = await fetchUsers()
  users.value = data.map((u: { id: number; real_name: string }) => ({ id: u.id, real_name: u.real_name }))
}

async function loadBookings() {
  loading.value = true
  try {
    const { data } = await fetchBookings({
      scenic_spot_id: filters.scenic_spot_id || undefined,
      owner_user_id: filters.owner_user_id ? Number(filters.owner_user_id) : undefined,
      created_by_user_id: filters.created_by_user_id ? Number(filters.created_by_user_id) : undefined,
      travel_date: filters.travelDate || undefined,
      ticket_status: filters.ticketStatus || undefined,
      processing_status: filters.processingStatus || undefined,
      keyword: filters.keyword || undefined,
    })
    tableData.value = data.items
  } catch (error) {
    ElMessage.error('业务单加载失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

async function handleDelete(row: { id: number; booking_no: string }) {
  await ElMessageBox.confirm(
    `确定要删除业务单「${row.booking_no}」吗？删除后不可恢复。`,
    '确认删除',
    {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    },
  )
  try {
    await deleteBooking(row.id)
    ElMessage.success('删除成功')
    await loadBookings()
  } catch (error) {
    ElMessage.error('删除失败')
    console.error(error)
  }
}

function resetFilters() {
  filters.scenic_spot_id = ''
  filters.owner_user_id = ''
  filters.created_by_user_id = ''
  filters.travelDate = ''
  filters.ticketStatus = ''
  filters.processingStatus = ''
  filters.keyword = ''
  void loadBookings()
}

onMounted(async () => {
  await Promise.all([loadScenicSpots(), loadUsers()])
  await loadBookings()
})
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <h1 class="page-title">业务单管理</h1>
        <p class="page-subtitle">按景点、日期、负责人、手机号和身份证号统一检索游客业务单</p>
      </div>
      <el-button type="primary" @click="router.push('/bookings/create')">新建业务单</el-button>
    </div>

    <SearchFilter>
      <el-select v-model="filters.scenic_spot_id" placeholder="景点" clearable style="width: 180px">
        <el-option
          v-for="item in scenicSpots"
          :key="item.id"
          :label="item.name"
          :value="String(item.id)"
        />
      </el-select>
      <el-select v-model="filters.owner_user_id" placeholder="负责人" clearable style="width: 140px">
        <el-option
          v-for="u in users"
          :key="u.id"
          :label="u.real_name"
          :value="String(u.id)"
        />
      </el-select>
      <el-select v-model="filters.created_by_user_id" placeholder="创建人" clearable style="width: 140px">
        <el-option
          v-for="u in users"
          :key="u.id"
          :label="u.real_name"
          :value="String(u.id)"
        />
      </el-select>
      <el-date-picker
        v-model="filters.travelDate"
        type="date"
        value-format="YYYY-MM-DD"
        placeholder="出行日期"
      />
        <el-select v-model="filters.ticketStatus" placeholder="出票状态" style="width: 160px">
        <el-option label="待出票" value="pending" />
        <el-option label="部分出票" value="partial" />
        <el-option label="已出票" value="issued" />
        <el-option label="出票失败" value="failed" />
      </el-select>
      <el-select v-model="filters.processingStatus" placeholder="处理状态" style="width: 160px">
        <el-option label="新建" value="new" />
        <el-option label="处理中" value="processing" />
        <el-option label="待确认" value="waiting_confirm" />
        <el-option label="已完成" value="done" />
      </el-select>
      <el-input
        v-model="filters.keyword"
        placeholder="姓名/手机号/身份证号"
        style="width: 220px"
      />
      <el-button type="primary" @click="loadBookings">查询</el-button>
      <el-button @click="resetFilters">重置</el-button>
      <el-button>导出</el-button>
    </SearchFilter>

    <el-card class="page-card booking-table-card">
      <el-table v-loading="loading" :data="tableData">
        <el-table-column prop="booking_no" label="业务单号" min-width="180" />
        <el-table-column prop="scenic_spot_name" label="景点" min-width="140" />
        <el-table-column prop="travel_date" label="日期" width="120" />
        <el-table-column label="出票状态" width="160">
          <template #default="{ row }">
            <StatusTag
              :value="row.ticket_status"
              type="ticket"
              :ticket-issued-count="row.ticket_issued_count"
              :tourist-count="row.tourist_count"
            />
          </template>
        </el-table-column>
        <el-table-column label="处理状态" width="120">
          <template #default="{ row }">
            <StatusTag :value="row.processing_status" type="processing" />
          </template>
        </el-table-column>
        <el-table-column prop="owner_name" label="负责人" width="120" />
        <el-table-column prop="created_by_name" label="创建人" width="120" />
        <el-table-column label="游客姓名/身份证号" min-width="220">
          <template #default="{ row }">
            <div class="tourist-list">
              <div
                v-for="(t, idx) in (row.tourists || [])"
                :key="idx"
                class="tourist-line"
              >
                {{ t.name }} {{ t.id_card_no }}
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="tourist_count" label="游客数" width="100" />
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="router.push(`/bookings/${row.id}`)">
              详情
            </el-button>
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<style scoped>
.booking-table-card {
  margin-top: 16px;
}

.tourist-list {
  line-height: 1.6;
}

.tourist-line {
  word-break: break-all;
}
</style>
