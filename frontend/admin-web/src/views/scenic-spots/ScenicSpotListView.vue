<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import { createScenicSpot, deleteScenicSpot, fetchScenicSpots } from '../../api/scenicSpot'

const loading = ref(false)
const tableData = ref<
  Array<{
    id: number
    name: string
    city: string | null
    address: string | null
    contact_person: string | null
    contact_phone: string | null
    status: string
  }>
>([])
const createVisible = ref(false)
const createForm = reactive({
  name: '',
  city: '',
  address: '',
  contact_person: '',
  contact_phone: '',
  status: 'enabled',
})
const createSaving = ref(false)

async function loadSpots() {
  loading.value = true
  try {
    const { data } = await fetchScenicSpots()
    tableData.value = data
  } catch (error) {
    ElMessage.error('景点列表加载失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

function openCreate() {
  createForm.name = ''
  createForm.city = ''
  createForm.address = ''
  createForm.contact_person = ''
  createForm.contact_phone = ''
  createForm.status = 'enabled'
  createVisible.value = true
}

async function handleCreate() {
  if (!createForm.name.trim()) {
    ElMessage.warning('请输入景点名称')
    return
  }
  createSaving.value = true
  try {
    await createScenicSpot({
      name: createForm.name.trim(),
      city: createForm.city.trim() || null,
      address: createForm.address.trim() || null,
      contact_person: createForm.contact_person.trim() || null,
      contact_phone: createForm.contact_phone.trim() || null,
      status: createForm.status,
    })
    ElMessage.success('新增成功')
    createVisible.value = false
    await loadSpots()
  } catch (error) {
    ElMessage.error('新增失败，请检查景点名称是否重复')
    console.error(error)
  } finally {
    createSaving.value = false
  }
}

async function handleDelete(row: { id: number; name: string }) {
  await ElMessageBox.confirm(
    `确定要删除景点「${row.name}」吗？`,
    '确认删除',
    {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    },
  )
  try {
    await deleteScenicSpot(row.id)
    ElMessage.success('删除成功')
    await loadSpots()
  } catch (error: unknown) {
    const err = error as { response?: { data?: { message?: string } } }
    ElMessage.error(err?.response?.data?.message || '删除失败')
    console.error(error)
  }
}

onMounted(loadSpots)
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <h1 class="page-title">景点管理</h1>
        <p class="page-subtitle">维护景点基础信息、联系人、地址和启用状态</p>
      </div>
      <el-button type="primary" @click="openCreate">新增景点</el-button>
    </div>

    <el-card class="page-card">
      <el-table v-loading="loading" :data="tableData">
        <el-table-column prop="name" label="景点名称" min-width="140" />
        <el-table-column prop="city" label="城市" width="100" />
        <el-table-column prop="address" label="地址" min-width="180" show-overflow-tooltip />
        <el-table-column prop="contact_person" label="联系人" width="100" />
        <el-table-column prop="contact_phone" label="联系电话" width="130" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'enabled' ? 'success' : 'info'" size="small">
              {{ row.status === 'enabled' ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="createVisible" title="新增景点" width="500px" :close-on-click-modal="false">
      <el-form :model="createForm" label-width="90px">
        <el-form-item label="景点名称" required>
          <el-input v-model="createForm.name" placeholder="请输入景点名称" maxlength="100" show-word-limit />
        </el-form-item>
        <el-form-item label="城市">
          <el-input v-model="createForm.city" placeholder="如：杭州" maxlength="50" />
        </el-form-item>
        <el-form-item label="地址">
          <el-input v-model="createForm.address" placeholder="详细地址" maxlength="255" show-word-limit />
        </el-form-item>
        <el-form-item label="联系人">
          <el-input v-model="createForm.contact_person" placeholder="联系人姓名" maxlength="50" />
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="createForm.contact_phone" placeholder="如：0571-88888888" maxlength="20" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="createForm.status" style="width: 100%">
            <el-option label="启用" value="enabled" />
            <el-option label="停用" value="disabled" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" :loading="createSaving" @click="handleCreate">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.page-card {
  margin-top: 16px;
}
</style>
