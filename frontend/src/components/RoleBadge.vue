<template>
  <span class="role-badge" :class="cls">{{ label }}</span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  role:   { type: String, required: true },  // HOST | PLAYER | SPECTATOR
  status: { type: String, default: 'ALIVE' }, // ALIVE | OUT
})

const label = computed(() => ({
  HOST:      'Host',
  PLAYER:    'ผู้เล่น',
  SPECTATOR: 'ผู้ชม',
})[props.role] ?? props.role)

const cls = computed(() => {
  if (props.status === 'OUT') return 'badge-out'
  return ({
    HOST:      'badge-host',
    PLAYER:    'badge-player',
    SPECTATOR: 'badge-spectator',
  })[props.role] ?? 'badge-default'
})
</script>

<style scoped>
.role-badge {
  display: inline-flex;
  align-items: center;
  padding: 2px 9px;
  border-radius: 99px;
  font-size: 11px;
  font-weight: 600;
  font-family: var(--font-heading);
  letter-spacing: 0.05em;
  white-space: nowrap;
}
.badge-host      { background: #1C1710; color: var(--color-gold);  border: 1px solid #3A2E10; }
.badge-player    { background: #0D1F14; color: var(--color-green); border: 1px solid #1A3D25; }
.badge-spectator { background: var(--color-card); color: var(--color-muted); border: 1px solid var(--color-border); }
.badge-out       { background: var(--color-red-bg); color: var(--color-red); border: 1px solid #5A2020; }
.badge-default   { background: var(--color-card); color: var(--color-muted); border: 1px solid var(--color-border); }
</style>
