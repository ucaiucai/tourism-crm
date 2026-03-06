<template>
  <el-card class="page-card">
    <div class="search-filter">
      <slot />
    </div>
  </el-card>
</template>

<style scoped>
.search-filter {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
}
</style>
