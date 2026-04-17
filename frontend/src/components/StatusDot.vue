<template>
  <span class="dot" :class="cls" :title="label" />
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  online: { type: Boolean, default: false },
  status: { type: String, default: 'ALIVE' },  // ALIVE | OUT
})

const isActive = computed(() => props.online && props.status === 'ALIVE')
const isOut    = computed(() => props.status === 'OUT')

const cls   = computed(() => isOut.value ? 'dot-out' : isActive.value ? 'dot-on' : 'dot-off')
const label = computed(() => isOut.value ? 'ออกจากเกมแล้ว' : isActive.value ? 'ออนไลน์' : 'ออฟไลน์')
</script>

<style scoped>
.dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}
.dot-on  { background: var(--color-green); box-shadow: 0 0 0 2px color-mix(in srgb, var(--color-green) 25%, transparent); }
.dot-off { background: var(--color-muted); }
.dot-out { background: var(--color-red); }
</style>
