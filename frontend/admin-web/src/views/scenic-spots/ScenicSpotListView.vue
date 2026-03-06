<template>
  <div>
    <div class="page-header">
      <div>
        <h1 class="page-title">景点管理</h1>
        <p class="page-subtitle">维护景点基础信息、联系人、地址和启用状态</p>
      </div>
      <el-button type="primary">新增景点</el-button>
    </div>

    <el-card class="page-card">
      <el-table :data="[
        { name: '杭州西湖', city: '杭州', contact_person: '陈经理', contact_phone: '0571-88888888', status: 'enabled' },
        { name: '乌镇', city: '嘉兴', contact_person: '王经理', contact_phone: '0573-66666666', status: 'enabled' },
      ]">
        <el-table-column prop="name" label="景点名称" />
        <el-table-column prop="city" label="城市" />
        <el-table-column prop="contact_person" label="联系人" />
        <el-table-column prop="contact_phone" label="联系电话" />
        <el-table-column prop="status" label="状态" />
      </el-table>
    </el-card>
  </div>
</template>
