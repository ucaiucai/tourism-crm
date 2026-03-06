<template>
  <div>
    <div class="page-header">
      <div>
        <h1 class="page-title">用户与角色</h1>
        <p class="page-subtitle">用于维护负责人、角色权限和内部人员账号状态</p>
      </div>
      <el-button type="primary">新增用户</el-button>
    </div>

    <el-card class="page-card">
      <el-table :data="[
        { username: 'admin', real_name: '系统管理员', phone: '13800000000', roles: 'admin', status: 'enabled' },
        { username: 'sales_li', real_name: '李婷', phone: '13800000001', roles: 'sales', status: 'enabled' },
        { username: 'operator_wang', real_name: '王俊', phone: '13800000002', roles: 'operator', status: 'enabled' },
      ]">
        <el-table-column prop="username" label="账号" />
        <el-table-column prop="real_name" label="姓名" />
        <el-table-column prop="phone" label="手机号" />
        <el-table-column prop="roles" label="角色" />
        <el-table-column prop="status" label="状态" />
      </el-table>
    </el-card>
  </div>
</template>
