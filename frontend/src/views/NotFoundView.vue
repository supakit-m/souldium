<template>
  <div class="not-found">
    <div class="content">
      <div class="code">404</div>
      <h1 class="title">หาหน้านี้ไม่เจอ</h1>
      <p class="desc">ห้องที่คุณหาอาจหมดเวลา หรือลิงก์ผิดพลาด</p>
      <RouterLink to="/" class="btn btn-primary">← กลับหน้าหลัก</RouterLink>
    </div>
  </div>
</template>

<script setup>
import { RouterLink } from 'vue-router'
</script>

<style scoped>
.not-found {
  min-height: 100dvh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}
.content {
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}
.code {
  font-family: var(--font-heading);
  font-size: 96px;
  font-weight: 800;
  line-height: 1;
  color: var(--color-border-hi);
  letter-spacing: -0.04em;
}
.title { font-size: 24px; font-weight: 700; margin: 0; }
.desc  { font-size: 15px; color: var(--color-muted); margin: 0; }
</style>
