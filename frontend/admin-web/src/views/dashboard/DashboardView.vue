<script setup lang="ts">
const metrics = [
  { label: '今日出行人数', value: 128, suffix: '人' },
  { label: '待出票业务单', value: 23, suffix: '单' },
  { label: '处理中业务单', value: 17, suffix: '单' },
  { label: '景点数量', value: 36, suffix: '个' },
]

const recentActivities = [
  '张三业务单已完成出票',
  '杭州西湖一日游新增 4 名游客',
  '负责人李婷更新了处理状态为待确认',
]
</script>

<template>
  <div>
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
          <el-table :data="[
            { scenicSpot: '杭州西湖', travelDate: '2026-03-06', visitors: 45 },
            { scenicSpot: '千岛湖', travelDate: '2026-03-06', visitors: 26 },
            { scenicSpot: '乌镇', travelDate: '2026-03-07', visitors: 18 },
          ]">
            <el-table-column prop="scenicSpot" label="景点" />
            <el-table-column prop="travelDate" label="日期" />
            <el-table-column prop="visitors" label="游客数" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card class="page-card">
          <template #header>最近动态</template>
          <el-timeline>
            <el-timeline-item
              v-for="item in recentActivities"
              :key="item"
              type="primary"
              :timestamp="'刚刚'"
            >
              {{ item }}
            </el-timeline-item>
          </el-timeline>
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
