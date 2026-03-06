<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

import { createBooking } from '../../api/booking'
import { fetchScenicSpots } from '../../api/scenicSpot'
import { fetchUsers } from '../../api/user'
import TouristFormTable from '../../components/TouristFormTable.vue'

const router = useRouter()
const saving = ref(false)
const scenicSpots = ref<Array<{ id: number; name: string }>>([])
const users = ref<Array<{ id: number; real_name: string }>>([])

const form = reactive({
  scenic_spot_id: '',
  travel_date: '',
  owner_user_id: '',
  ticket_status: 'pending',
  processing_status: 'new',
  remark: '',
})

const tourists = ref([
  {
    name: '',
    id_card_no: '',
    mobile: '',
    vehicle_no: '',
  },
])

async function loadOptions() {
  const [spotsResponse, usersResponse] = await Promise.all([fetchScenicSpots(), fetchUsers()])
  scenicSpots.value = spotsResponse.data
  users.value = usersResponse.data
}

async function handleSubmit() {
  saving.value = true
  try {
    const payload = {
      scenic_spot_id: Number(form.scenic_spot_id),
      travel_date: dayjs(form.travel_date).format('YYYY-MM-DD'),
      owner_user_id: form.owner_user_id ? Number(form.owner_user_id) : undefined,
      ticket_status: form.ticket_status,
      processing_status: form.processing_status,
      remark: form.remark,
      source_channel: 'admin-web',
      tourists: tourists.value.map((item) => ({
        ...item,
        vehicle_no: item.vehicle_no || null,
      })),
    }
    const { data } = await createBooking(payload)
    ElMessage.success('业务单创建成功')
    await router.push(`/bookings/${data.id}`)
  } catch (error) {
    ElMessage.error('业务单创建失败，请检查表单信息')
    console.error(error)
  } finally {
    saving.value = false
  }
}

onMounted(loadOptions)
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <h1 class="page-title">新建业务单</h1>
        <p class="page-subtitle">支持录入景点、日期、负责人以及一个或多个游客信息</p>
      </div>
      <div>
        <el-button>保存草稿</el-button>
        <el-button :loading="saving" type="primary" @click="handleSubmit">提交业务单</el-button>
      </div>
    </div>

    <el-card class="page-card">
      <el-form label-width="100px">
        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="景点">
              <el-select v-model="form.scenic_spot_id" placeholder="请选择景点">
                <el-option
                  v-for="item in scenicSpots"
                  :key="item.id"
                  :label="item.name"
                  :value="String(item.id)"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="出行日期">
              <el-date-picker
                v-model="form.travel_date"
                type="date"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="负责人">
              <el-select v-model="form.owner_user_id" placeholder="请选择负责人">
                <el-option
                  v-for="item in users"
                  :key="item.id"
                  :label="item.real_name"
                  :value="String(item.id)"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="出票状态">
              <el-select v-model="form.ticket_status">
                <el-option label="待出票" value="pending" />
                <el-option label="已出票" value="issued" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="处理状态">
              <el-select v-model="form.processing_status">
                <el-option label="新建" value="new" />
                <el-option label="处理中" value="processing" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="填写跟进说明" />
        </el-form-item>

        <el-divider content-position="left">游客明细</el-divider>
        <TouristFormTable v-model="tourists" />
      </el-form>
    </el-card>
  </div>
</template>
