<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

import { fetchDashboard } from '../../api/dashboard'

const loading = ref(false)
const metrics = ref([
  { label: '今日出行人数', value: 0, suffix: '人' },
  { label: '待出票业务单', value: 0, suffix: '单' },
  { label: '处理中业务单', value: 0, suffix: '单' },
  { label: '景点数量', value: 0, suffix: '个' },
])
const spotStats = ref<Array<{ scenic_spot: string; travel_date: string; visitors: number }>>([])
const recentActivities = ref<Array<{ text: string; timestamp: string }>>([])

async function loadDashboard() {
  loading.value = true
  try {
    const { data } = await fetchDashboard()
    metrics.value = [
      { label: '今日出行人数', value: data.metrics.today_visitors, suffix: '人' },
      { label: '待出票业务单', value: data.metrics.pending_ticket_count, suffix: '单' },
      { label: '处理中业务单', value: data.metrics.processing_count, suffix: '单' },
      { label: '景点数量', value: data.metrics.scenic_spot_count, suffix: '个' },
    ]
    spotStats.value = data.spot_stats
    recentActivities.value = data.recent_activities
  } catch (error) {
    ElMessage.error('看板数据加载失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

function formatTime(ts: string) {
  if (!ts) return ''
  const d = dayjs(ts)
  const now = dayjs()
  const diffMin = now.diff(d, 'minute')
  if (diffMin < 1) return '刚刚'
  if (diffMin < 60) return `${diffMin} 分钟前`
  const diffHour = now.diff(d, 'hour')
  if (diffHour < 24) return `${diffHour} 小时前`
  return d.format('MM-DD HH:mm')
}

onMounted(loadDashboard)
</script>

<template>
  <div v-loading="loading">
    <div class="page-header">
      <div>
        <h1 class="page-title">运营看板</h1>
        <p class="page-subtitle">集中展示今日待处理事项、出行人数和业务进度概览</p>
      </div>
    </div>

    <el-row :gutter="16">
      <el-col v-for="item in metrics" :key="item.label" :span="6">
        <el-card class="page-card metric-card">
          <div class="metric-label">{{ item.label }}</div>
          <div class="metric-value">{{ item.value }}{{ item.suffix }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="section-row">
      <el-col :span="14">
        <el-card class="page-card">
          <template #header>今日重点景点</template>
          <el-table :data="spotStats">
            <el-table-column prop="scenic_spot" label="景点" />
            <el-table-column prop="travel_date" label="日期" width="120" />
            <el-table-column prop="visitors" label="游客数" width="100" />
          </el-table>
          <el-empty v-if="spotStats.length === 0" description="暂无数据" :image-size="80" />
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card class="page-card">
          <template #header>最近动态</template>
          <el-timeline v-if="recentActivities.length > 0">
            <el-timeline-item
              v-for="(item, idx) in recentActivities"
              :key="idx"
              type="primary"
              :timestamp="formatTime(item.timestamp)"
            >
              {{ item.text }}
            </el-timeline-item>
          </el-timeline>
          <el-empty v-else description="暂无动态" :image-size="80" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<style scoped>
.metric-card {
  margin-bottom: 16px;
}

.metric-label {
  color: #6b7280;
  font-size: 13px;
}

.metric-value {
  margin-top: 12px;
  font-size: 32px;
  font-weight: 700;
}

.section-row {
  margin-top: 8px;
}
</style>
