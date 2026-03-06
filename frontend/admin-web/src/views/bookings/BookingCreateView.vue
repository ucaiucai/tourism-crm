<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

import { createBooking } from '../../api/booking'
import { fetchScenicSpots } from '../../api/scenicSpot'
import { fetchUsers } from '../../api/user'
import { useAuthStore } from '../../stores/auth'
import TouristFormTable from '../../components/TouristFormTable.vue'

const router = useRouter()
const authStore = useAuthStore()
const saving = ref(false)
const scenicSpots = ref<Array<{ id: number; name: string }>>([])
const users = ref<Array<{ id: number; real_name: string }>>([])

const form = reactive({
  scenic_spot_id: '',
  travel_date: dayjs().add(1, 'day').format('YYYY-MM-DD'),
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

const quickInput = ref('')

async function loadOptions() {
  const [spotsResponse, usersResponse] = await Promise.all([fetchScenicSpots(), fetchUsers()])
  scenicSpots.value = spotsResponse.data
  users.value = usersResponse.data
  if (scenicSpots.value.length > 0 && !form.scenic_spot_id) {
    form.scenic_spot_id = String(scenicSpots.value[0].id)
  }
  if (authStore.user && !form.owner_user_id) {
    form.owner_user_id = String(authStore.user.id)
  }
}

function parseQuickInput(text: string): Array<{ name: string; id_card_no: string; mobile: string; vehicle_no?: string }> {
  const lines = text.trim().split(/\r?\n/).filter((l) => l.trim())
  const result: Array<{ name: string; id_card_no: string; mobile: string; vehicle_no?: string }> = []
  const re = /^([^\s]+)\s+(\d{15}|\d{17}[\dXx])\s+(\d{11})(?:\s+(.*))?/
  for (const line of lines) {
    const m = line.trim().match(re)
    if (m) {
      result.push({
        name: m[1],
        id_card_no: m[2],
        mobile: m[3],
        vehicle_no: m[4]?.trim() || undefined,
      })
    }
  }
  return result
}

function applyQuickInput() {
  const parsed = parseQuickInput(quickInput.value)
  if (parsed.length === 0) {
    ElMessage.warning('未识别到有效游客信息，格式：姓名 身份证号 手机号，每行一人')
    return
  }
  tourists.value = parsed
  ElMessage.success(`已识别 ${parsed.length} 名游客`)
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
        <el-form-item label="快速录入">
          <el-input
            v-model="quickInput"
            type="textarea"
            :rows="4"
            placeholder="每行一人，格式：姓名 身份证号 手机号 [车牌号]&#10;例：张三 140121198801294657 17388888888&#10;李四 330101199202023456 13800000012"
          />
          <el-button type="primary" plain size="small" class="quick-apply-btn" @click="applyQuickInput">
            识别并填入
          </el-button>
        </el-form-item>
        <TouristFormTable v-model="tourists" />
      </el-form>
    </el-card>
  </div>
</template>

<style scoped>
.quick-apply-btn {
  margin-top: 8px;
}
</style>
