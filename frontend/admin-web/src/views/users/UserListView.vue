<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import { createUser, deleteUser, fetchRoles, fetchUsers, updateUser } from '../../api/user'

const loading = ref(false)
const tableData = ref<
  Array<{
    id: number
    username: string
    real_name: string
    phone: string | null
    status: string
    role_codes: string[]
  }>
>([])
const roles = ref<Array<{ label: string; value: string }>>([])
const createVisible = ref(false)
const editVisible = ref(false)
const editId = ref<number | null>(null)
const createForm = reactive({
  username: '',
  password: '',
  real_name: '',
  phone: '',
  status: 'enabled',
  role_codes: [] as string[],
})
const editForm = reactive({
  real_name: '',
  phone: '',
  status: 'enabled',
  role_codes: [] as string[],
  password: '',
})
const createSaving = ref(false)
const editSaving = ref(false)

async function loadUsers() {
  loading.value = true
  try {
    const { data } = await fetchUsers()
    tableData.value = data
  } catch (error) {
    ElMessage.error('用户列表加载失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

async function loadRoles() {
  try {
    const { data } = await fetchRoles()
    roles.value = data
  } catch (error) {
    console.error(error)
  }
}

function openCreate() {
  createForm.username = ''
  createForm.password = ''
  createForm.real_name = ''
  createForm.phone = ''
  createForm.status = 'enabled'
  createForm.role_codes = []
  createVisible.value = true
}

async function handleCreate() {
  if (!createForm.username.trim()) {
    ElMessage.warning('请输入账号')
    return
  }
  if (!createForm.password || createForm.password.length < 6) {
    ElMessage.warning('请输入至少 6 位密码')
    return
  }
  if (!createForm.real_name.trim()) {
    ElMessage.warning('请输入姓名')
    return
  }
  createSaving.value = true
  try {
    await createUser({
      username: createForm.username.trim(),
      password: createForm.password,
      real_name: createForm.real_name.trim(),
      phone: createForm.phone.trim() || null,
      status: createForm.status,
      role_codes: createForm.role_codes,
    })
    ElMessage.success('新增成功')
    createVisible.value = false
    await loadUsers()
  } catch (error: unknown) {
    const err = error as { response?: { data?: { message?: string } } }
    ElMessage.error(err?.response?.data?.message || '新增失败')
    console.error(error)
  } finally {
    createSaving.value = false
  }
}

function openEdit(row: (typeof tableData.value)[0]) {
  editId.value = row.id
  editForm.real_name = row.real_name
  editForm.phone = row.phone ?? ''
  editForm.status = row.status
  editForm.role_codes = [...row.role_codes]
  editForm.password = ''
  editVisible.value = true
}

async function handleEdit() {
  if (!editId.value) return
  if (!editForm.real_name.trim()) {
    ElMessage.warning('请输入姓名')
    return
  }
  if (editForm.password && editForm.password.length < 6) {
    ElMessage.warning('新密码至少 6 位')
    return
  }
  editSaving.value = true
  try {
    const payload: Record<string, unknown> = {
      real_name: editForm.real_name.trim(),
      phone: editForm.phone.trim() || null,
      status: editForm.status,
      role_codes: editForm.role_codes,
    }
    if (editForm.password) payload.password = editForm.password
    await updateUser(editId.value, payload)
    ElMessage.success('保存成功')
    editVisible.value = false
    await loadUsers()
  } catch (error: unknown) {
    const err = error as { response?: { data?: { message?: string } } }
    ElMessage.error(err?.response?.data?.message || '保存失败')
    console.error(error)
  } finally {
    editSaving.value = false
  }
}

async function handleDelete(row: { id: number; username: string; real_name: string }) {
  await ElMessageBox.confirm(
    `确定要删除用户「${row.real_name}（${row.username}）」吗？`,
    '确认删除',
    {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    },
  )
  try {
    await deleteUser(row.id)
    ElMessage.success('删除成功')
    await loadUsers()
  } catch (error: unknown) {
    const err = error as { response?: { data?: { message?: string } } }
    ElMessage.error(err?.response?.data?.message || '删除失败')
    console.error(error)
  }
}

function roleLabels(codes: string[]) {
  return codes.map((c) => roles.value.find((r) => r.value === c)?.label ?? c).join('、')
}

onMounted(async () => {
  await loadRoles()
  await loadUsers()
})
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <h1 class="page-title">用户与角色</h1>
        <p class="page-subtitle">用于维护负责人、角色权限和内部人员账号状态</p>
      </div>
      <el-button type="primary" @click="openCreate">新增用户</el-button>
    </div>

    <el-card class="page-card">
      <el-table v-loading="loading" :data="tableData">
        <el-table-column prop="username" label="账号" min-width="120" />
        <el-table-column prop="real_name" label="姓名" width="100" />
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column label="角色" min-width="140">
          <template #default="{ row }">
            {{ roleLabels(row.role_codes) || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'enabled' ? 'success' : 'info'" size="small">
              {{ row.status === 'enabled' ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="createVisible" title="新增用户" width="500px" :close-on-click-modal="false">
      <el-form :model="createForm" label-width="90px">
        <el-form-item label="账号" required>
          <el-input v-model="createForm.username" placeholder="3-50 位字符" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="密码" required>
          <el-input v-model="createForm.password" type="password" placeholder="至少 6 位" show-password />
        </el-form-item>
        <el-form-item label="姓名" required>
          <el-input v-model="createForm.real_name" placeholder="真实姓名" maxlength="50" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="createForm.phone" placeholder="如：13800000000" maxlength="20" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="createForm.role_codes" multiple placeholder="选择角色" style="width: 100%">
            <el-option v-for="r in roles" :key="r.value" :label="r.label" :value="r.value" />
          </el-select>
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

    <el-dialog v-model="editVisible" title="编辑用户" width="500px" :close-on-click-modal="false">
      <el-form :model="editForm" label-width="90px">
        <el-form-item label="姓名" required>
          <el-input v-model="editForm.real_name" placeholder="真实姓名" maxlength="50" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="editForm.phone" placeholder="如：13800000000" maxlength="20" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="editForm.role_codes" multiple placeholder="选择角色" style="width: 100%">
            <el-option v-for="r in roles" :key="r.value" :label="r.label" :value="r.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="editForm.password" type="password" placeholder="不修改请留空" show-password />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="editForm.status" style="width: 100%">
            <el-option label="启用" value="enabled" />
            <el-option label="停用" value="disabled" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="editSaving" @click="handleEdit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.page-card {
  margin-top: 16px;
}
</style>
