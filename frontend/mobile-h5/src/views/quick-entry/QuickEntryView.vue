<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { showFailToast, showSuccessToast } from 'vant'

import { createQuickEntry, fetchScenicSpots } from '../../api/booking'
import { useMobileAuthStore } from '../../stores/auth'

const form = reactive({
  scenic_spot_id: '',
  scenic_spot_name: '',
  travel_date: '',
  touristName: '',
  idCardNo: '',
  mobile: '',
  vehicleNo: '',
  ticketStatus: 'pending',
  processingStatus: 'new',
  remark: '',
})
const authStore = useMobileAuthStore()
const scenicSpots = ref<Array<{ id: number; name: string }>>([])
const submitting = ref(false)
const showPicker = ref(false)

function handleSpotConfirm(event: { selectedOptions?: Array<{ value?: string; text?: string }> }) {
  form.scenic_spot_id = event.selectedOptions?.[0]?.value || ''
  form.scenic_spot_name = event.selectedOptions?.[0]?.text || ''
  showPicker.value = false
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
    showFailToast('请先在首页使用演示账号登录')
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
      tourists: [
        {
          name: form.touristName,
          id_card_no: form.idCardNo,
          mobile: form.mobile,
          vehicle_no: form.vehicleNo || null,
        },
      ],
    })
    showSuccessToast('提交成功')
    form.scenic_spot_id = ''
    form.scenic_spot_name = ''
    form.travel_date = ''
    form.touristName = ''
    form.idCardNo = ''
    form.mobile = ''
    form.vehicleNo = ''
    form.ticketStatus = 'pending'
    form.processingStatus = 'new'
    form.remark = ''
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
        @click="showPicker = true"
      />
      <van-popup v-model:show="showPicker" position="bottom">
        <van-picker
          :columns="scenicSpots.map((item) => ({ text: item.name, value: String(item.id) }))"
          @cancel="showPicker = false"
          @confirm="handleSpotConfirm"
        />
      </van-popup>
      <van-field v-model="form.travel_date" label="日期" placeholder="YYYY-MM-DD" />
      <van-field v-model="form.touristName" label="姓名" placeholder="请输入游客姓名" />
      <van-field v-model="form.idCardNo" label="身份证号" placeholder="请输入身份证号" />
      <van-field v-model="form.mobile" label="手机号" placeholder="请输入手机号" />
      <van-field v-model="form.vehicleNo" label="车牌号" placeholder="可选" />
      <van-field v-model="form.ticketStatus" label="出票状态" placeholder="pending" />
      <van-field v-model="form.processingStatus" label="处理状态" placeholder="new" />
      <van-field
        v-model="form.remark"
        label="备注"
        type="textarea"
        rows="3"
        autosize
        placeholder="补充说明"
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
.action-wrap {
  padding: 16px;
}
</style>
