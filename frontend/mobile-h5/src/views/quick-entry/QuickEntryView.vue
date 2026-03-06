<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { showFailToast, showSuccessToast } from 'vant'
import dayjs from 'dayjs'

import { createQuickEntry, fetchScenicSpots } from '../../api/booking'
import { useMobileAuthStore } from '../../stores/auth'

const form = reactive({
  scenic_spot_id: '',
  scenic_spot_name: '',
  travel_date: dayjs().add(1, 'day').format('YYYY-MM-DD'),
  ticketStatus: 'pending',
  processingStatus: 'new',
  remark: '',
})
const authStore = useMobileAuthStore()
const scenicSpots = ref<Array<{ id: number; name: string }>>([])
const submitting = ref(false)
const showSpotPicker = ref(false)
const showDatePicker = ref(false)
const datePickerValue = ref<string[]>(['2025', '01', '01'])
const showTicketPicker = ref(false)
const showProcessingPicker = ref(false)
const quickInput = ref('')
const tourists = ref<Array<{ name: string; id_card_no: string; mobile: string; vehicle_no?: string }>>([
  { name: '', id_card_no: '', mobile: '', vehicle_no: '' },
])

const ticketOptions = [
  { text: '待出票', value: 'pending' },
  { text: '已出票', value: 'issued' },
  { text: '部分出票', value: 'partial' },
  { text: '出票失败', value: 'failed' },
]
const processingOptions = [
  { text: '新建', value: 'new' },
  { text: '处理中', value: 'processing' },
  { text: '待确认', value: 'waiting_confirm' },
  { text: '已完成', value: 'done' },
]

const minDate = new Date()
const maxDate = new Date(dayjs().add(1, 'year').valueOf())

function handleSpotConfirm(event: { selectedOptions?: Array<{ value?: string; text?: string }> }) {
  form.scenic_spot_id = event.selectedOptions?.[0]?.value || ''
  form.scenic_spot_name = event.selectedOptions?.[0]?.text || ''
  showSpotPicker.value = false
}

function openDatePicker() {
  const base = form.travel_date || dayjs().add(1, 'day').format('YYYY-MM-DD')
  datePickerValue.value = base.split('-')
  showDatePicker.value = true
}

function handleDateConfirm(event: { selectedValues: string[] }) {
  const [y, m, d] = event.selectedValues
  form.travel_date = [y, (m || '01').padStart(2, '0'), (d || '01').padStart(2, '0')].join('-')
  showDatePicker.value = false
}

function handleTicketConfirm(event: { selectedOptions?: Array<{ value?: string; text?: string }> }) {
  form.ticketStatus = event.selectedOptions?.[0]?.value || 'pending'
  showTicketPicker.value = false
}

function handleProcessingConfirm(event: { selectedOptions?: Array<{ value?: string; text?: string }> }) {
  form.processingStatus = event.selectedOptions?.[0]?.value || 'new'
  showProcessingPicker.value = false
}

function parseQuickInput(text: string): Array<{ name: string; id_card_no: string; mobile: string; vehicle_no?: string }> {
  const lines = text.trim().split(/\r?\n/).filter((l) => l.trim())
  const result: Array<{ name: string; id_card_no: string; mobile: string; vehicle_no?: string }> = []
  const re = /^([^\s]+)\s+(\d{15}|\d{17}[\dXx])\s+(\d{11})(?:\s+(.*))?/
  for (const line of lines) {
    const m = line.trim().match(re)
    if (m) {
      result.push({
        name: m[1] ?? '',
        id_card_no: m[2] ?? '',
        mobile: m[3] ?? '',
        vehicle_no: m[4]?.trim() || undefined,
      })
    }
  }
  return result
}

function applyQuickInput() {
  const parsed = parseQuickInput(quickInput.value)
  if (parsed.length === 0) {
    showFailToast('未识别到有效游客信息，格式：姓名 身份证号 手机号，每行一人')
    return
  }
  tourists.value = parsed
  showSuccessToast(`已识别 ${parsed.length} 名游客`)
}

async function loadScenicSpots() {
  try {
    const { data } = await fetchScenicSpots()
    scenicSpots.value = data
  } catch (error) {
    console.error(error)
  }
}

async function handleSubmit() {
  if (!authStore.isLoggedIn) {
    showFailToast('请先在首页登录')
    return
  }
  if (!form.scenic_spot_id) {
    showFailToast('请选择景点')
    return
  }
  if (!form.travel_date) {
    showFailToast('请选择出行日期')
    return
  }
  const validTourists = tourists.value.filter((t) => t.name.trim() && t.id_card_no.trim() && t.mobile.trim())
  if (validTourists.length === 0) {
    showFailToast('请至少填写一名游客信息')
    return
  }

  submitting.value = true
  try {
    await createQuickEntry({
      scenic_spot_id: Number(form.scenic_spot_id),
      travel_date: form.travel_date,
      ticket_status: form.ticketStatus,
      processing_status: form.processingStatus,
      source_channel: 'mobile-h5',
      remark: form.remark,
      tourists: validTourists.map((t) => ({
        name: t.name,
        id_card_no: t.id_card_no,
        mobile: t.mobile,
        vehicle_no: t.vehicle_no || null,
      })),
    })
    showSuccessToast('提交成功')
    form.scenic_spot_id = ''
    form.scenic_spot_name = ''
    form.travel_date = dayjs().add(1, 'day').format('YYYY-MM-DD')
    form.ticketStatus = 'pending'
    form.processingStatus = 'new'
    form.remark = ''
    quickInput.value = ''
    tourists.value = [{ name: '', id_card_no: '', mobile: '', vehicle_no: '' }]
  } catch (error) {
    showFailToast('提交失败，请检查输入信息')
    console.error(error)
  } finally {
    submitting.value = false
  }
}

onMounted(loadScenicSpots)
</script>

<template>
  <div class="mobile-page">
    <van-nav-bar title="快捷录入" left-arrow @click-left="$router.back()" />

    <van-form class="mobile-section">
      <van-field
        v-model="form.scenic_spot_name"
        is-link
        readonly
        label="景点"
        placeholder="请选择景点"
        @click="showSpotPicker = true"
      />
      <van-popup v-model:show="showSpotPicker" position="bottom">
        <van-picker
          :columns="scenicSpots.map((item) => ({ text: item.name, value: String(item.id) }))"
          @cancel="showSpotPicker = false"
          @confirm="handleSpotConfirm"
        />
      </van-popup>

      <van-field
        v-model="form.travel_date"
        is-link
        readonly
        label="出行日期"
        placeholder="请选择日期"
        @click="openDatePicker"
      />
      <van-popup v-model:show="showDatePicker" position="bottom">
        <van-date-picker
          v-model="datePickerValue"
          title="选择日期"
          :min-date="minDate"
          :max-date="maxDate"
          @confirm="handleDateConfirm"
          @cancel="showDatePicker = false"
        />
      </van-popup>

      <van-field
        :model-value="ticketOptions.find((o) => o.value === form.ticketStatus)?.text"
        is-link
        readonly
        label="出票状态"
        placeholder="请选择"
        @click="showTicketPicker = true"
      />
      <van-popup v-model:show="showTicketPicker" position="bottom">
        <van-picker
          :columns="ticketOptions"
          @cancel="showTicketPicker = false"
          @confirm="handleTicketConfirm"
        />
      </van-popup>

      <van-field
        :model-value="processingOptions.find((o) => o.value === form.processingStatus)?.text"
        is-link
        readonly
        label="处理状态"
        placeholder="请选择"
        @click="showProcessingPicker = true"
      />
      <van-popup v-model:show="showProcessingPicker" position="bottom">
        <van-picker
          :columns="processingOptions"
          @cancel="showProcessingPicker = false"
          @confirm="handleProcessingConfirm"
        />
      </van-popup>

      <van-cell-group inset class="quick-input-group">
        <van-field
          v-model="quickInput"
          type="textarea"
          label="快速录入"
          rows="4"
          placeholder="每行一人：姓名 身份证号 手机号 [车牌号]，例：张三 140101199001011234 17388888888"
        />
        <van-button size="small" type="primary" plain block @click="applyQuickInput">
          识别并填入
        </van-button>
      </van-cell-group>

      <van-cell v-if="tourists.length > 0" title="已识别游客" :value="`${tourists.length} 人`" />
      <van-cell
        v-for="(t, idx) in tourists"
        :key="idx"
        :title="t.name || '未填写'"
        :label="`${t.id_card_no || '-'} · ${t.mobile || '-'}`"
      />

      <van-field
        v-model="form.remark"
        label="备注"
        type="textarea"
        rows="2"
        autosize
        placeholder="补充说明（可选）"
      />

      <div class="action-wrap">
        <van-button :loading="submitting" round block type="primary" @click="handleSubmit">
          提交业务单
        </van-button>
      </div>
    </van-form>
  </div>
</template>

<style scoped>
.quick-input-group {
  margin: 12px 0;
}

.quick-input-group .van-button {
  margin-top: 8px;
}

.action-wrap {
  padding: 16px;
}
</style>
