<script setup lang="ts">
type TouristRow = {
  name: string
  id_card_no: string
  mobile: string
  vehicle_no?: string
}

const model = defineModel<TouristRow[]>({
  default: () => [
    {
      name: '',
      id_card_no: '',
      mobile: '',
      vehicle_no: '',
    },
  ],
})

function addRow() {
  model.value.push({
    name: '',
    id_card_no: '',
    mobile: '',
    vehicle_no: '',
  })
}

function removeRow(index: number) {
  if (model.value.length === 1) return
  model.value.splice(index, 1)
}
</script>

<template>
  <div class="tourist-form-table">
    <div
      v-for="(tourist, index) in model"
      :key="index"
      class="tourist-row"
    >
      <el-input v-model="tourist.name" placeholder="游客姓名" />
      <el-input v-model="tourist.id_card_no" placeholder="身份证号" />
      <el-input v-model="tourist.mobile" placeholder="手机号" />
      <el-input v-model="tourist.vehicle_no" placeholder="车牌号（可选）" />
      <el-button @click="removeRow(index)">删除</el-button>
    </div>
    <el-button type="primary" plain @click="addRow">新增游客</el-button>
  </div>
</template>

<style scoped>
.tourist-form-table {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.tourist-row {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr)) 80px;
  gap: 12px;
}
</style>
