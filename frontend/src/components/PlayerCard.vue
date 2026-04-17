<template>
  <div class="player-card" :class="{ 'is-me': isMe, 'is-out': player.status === 'OUT' }">
    <!-- Avatar -->
    <div class="avatar" :class="`av-${player.role?.toLowerCase()}`">
      {{ initials }}
    </div>

    <!-- Info -->
    <div class="info">
      <div class="name">
        {{ player.name }}
        <span v-if="isMe" class="you-tag">คุณ</span>
      </div>
      <div class="meta">
        <StatusDot :online="player.is_online" :status="player.status" />
        <RoleBadge :role="player.role" :status="player.status" />
      </div>
    </div>

    <!-- Right slot (secret card visible to host, or action) -->
    <div class="right-slot">
      <slot name="right">
        <span v-if="showCard && player.secret_card" class="secret-pill">
          {{ player.secret_card }}
        </span>
      </slot>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import StatusDot from './StatusDot.vue'
import RoleBadge from './RoleBadge.vue'

const props = defineProps({
  player:   { type: Object, required: true },
  isMe:     { type: Boolean, default: false },
  showCard: { type: Boolean, default: false },  // host view shows the card
})

const initials = computed(() =>
  props.player.name
    ?.split(' ')
    .map(w => w[0])
    .join('')
    .slice(0, 2)
    .toUpperCase() ?? '?'
)
</script>

<style scoped>
.player-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  background: var(--color-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  transition: border-color 0.15s, opacity 0.2s;
}
.player-card.is-me   { border-color: var(--color-gold-dim); }
.player-card.is-out  { opacity: 0.5; }

/* Avatar */
.avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-heading);
  font-size: 13px;
  font-weight: 700;
  flex-shrink: 0;
}
.av-host      { background: #1C1710; color: var(--color-gold); border: 1px solid #3A2E10; }
.av-player    { background: #0D1F14; color: var(--color-green); border: 1px solid #1A3D25; }
.av-spectator { background: var(--color-surface); color: var(--color-muted); border: 1px solid var(--color-border); }

.info   { flex: 1; min-width: 0; }
.name   {
  font-size: 14px;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  display: flex;
  align-items: center;
  gap: 6px;
}
.you-tag {
  font-size: 10px;
  font-weight: 600;
  font-family: var(--font-heading);
  padding: 1px 6px;
  border-radius: 99px;
  background: var(--color-gold-bg);
  color: var(--color-gold);
  border: 1px solid var(--color-gold-dim);
  letter-spacing: 0.05em;
}
.meta {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 4px;
}

.right-slot { flex-shrink: 0; }

.secret-pill {
  font-size: 12px;
  padding: 3px 10px;
  border-radius: 99px;
  background: var(--color-surface);
  color: var(--color-text);
  border: 1px solid var(--color-border-hi);
  white-space: nowrap;
  max-width: 100px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: inline-block;
}
</style>
