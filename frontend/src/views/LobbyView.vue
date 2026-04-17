<template>
  <div class="page">
    <div class="page-inner">
      <!-- Top bar -->
      <div class="top-bar">
        <div>
          <p class="label">รหัสห้อง</p>
          <div class="room-code-row">
            <span class="room-code">{{ roomId }}</span>
            <button
              class="copy-btn"
              @click="copyCode"
              :title="copied ? 'คัดลอกแล้ว!' : 'คัดลอก'"
            >
              <svg
                v-if="!copied"
                width="16"
                height="16"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <rect x="9" y="9" width="13" height="13" rx="2" />
                <path
                  d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"
                />
              </svg>
              <svg
                v-else
                width="16"
                height="16"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <polyline points="20 6 9 17 4 12" />
              </svg>
            </button>
          </div>
        </div>
        <button class="btn btn-ghost btn-sm" @click="leaveRoom">ออก</button>
      </div>

      <!-- Connection status -->
      <div v-if="!store.isConnected" class="conn-banner">
        <div class="conn-dot" />
        กำลังเชื่อมต่อ...
      </div>

      <!-- Player list -->
      <section class="section">
        <div class="section-header">
          <p class="label">ผู้เล่นในห้อง</p>
          <span class="count-pill">{{ store.players.length }} คน</span>
        </div>
        <TransitionGroup name="slide-up" tag="div" class="player-list">
          <PlayerCard
            v-for="p in store.players"
            :key="p.id"
            :player="p"
            :isMe="p.id === store.myId"
          />
        </TransitionGroup>
        <div v-if="store.players.length === 0" class="empty-players">
          รอผู้เล่นเข้าร่วม...
        </div>
      </section>

      <!-- Host controls -->
      <div v-if="store.isHost" class="host-section">
        <hr class="divider" />
        <p class="label">ตัวเลือก Host</p>
        <div class="host-controls">
          <button
            class="btn btn-primary btn-full btn-lg"
            :disabled="activePlayers < 1 || !store.isConnected"
            @click="ws.startGame()"
          >
            <svg
              width="18"
              height="18"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <polygon points="5 3 19 12 5 21 5 3" />
            </svg>
            เริ่มเกม ({{ activePlayers }} คนพร้อม)
          </button>
          <p v-if="activePlayers < 1" class="hint">
            ต้องมีผู้เล่นอย่างน้อย 1 คน
          </p>
        </div>
      </div>

      <!-- Non-host waiting -->
      <div v-else class="waiting-section">
        <div class="waiting-anim">
          <span
            v-for="n in 3"
            :key="n"
            class="dot-bounce"
            :style="{ animationDelay: n * 0.15 + 's' }"
          />
        </div>
        <p class="waiting-text">รอ Host เริ่มเกม</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import PlayerCard from "@/components/PlayerCard.vue";
import { useGameStore } from "@/stores/gameStore";
import { useWebSocket } from "@/composables/useWebSocket";

const route = useRoute();
const router = useRouter();
const store = useGameStore();
const ws = useWebSocket();
const roomId = computed(() => route.params.roomId);
const copied = ref(false);

const activePlayers = computed(
  () =>
    store.players.filter(
      (p) => ["PLAYER", "HOST"].includes(p.role) && p.status === "ALIVE",
    ).length,
);

onMounted(() => ws.connect(roomId.value));
onUnmounted(() => ws.cleanup());

function copyCode() {
  navigator.clipboard.writeText(roomId.value);
  copied.value = true;
  setTimeout(() => {
    copied.value = false;
  }, 1800);
}

function leaveRoom() {
  ws.leaveRoom();
  router.push({ name: "home" });
}
</script>

<style scoped>
.page {
  min-height: 100dvh;
  padding: 20px 16px 40px;
}
.page-inner {
  max-width: 480px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.top-bar {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
}
.room-code-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 4px;
}
.room-code {
  font-family: var(--font-heading);
  font-size: 28px;
  font-weight: 800;
  letter-spacing: 0.15em;
  color: var(--color-gold);
}
.copy-btn {
  background: var(--color-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--color-muted);
  transition: all 0.15s;
}
.copy-btn:hover {
  color: var(--color-gold);
  border-color: var(--color-gold-dim);
}

.conn-banner {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 14px;
  background: var(--color-gold-bg);
  border: 1px solid var(--color-gold-dim);
  border-radius: var(--radius-md);
  font-size: 13px;
  color: var(--color-gold);
}
.conn-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--color-gold);
  animation: pulse 1s ease infinite;
}
@keyframes pulse {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.3;
  }
}

.section {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.count-pill {
  font-size: 12px;
  padding: 2px 10px;
  border-radius: 99px;
  background: var(--color-card);
  border: 1px solid var(--color-border);
  color: var(--color-muted);
  font-family: var(--font-heading);
}

.player-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.empty-players {
  text-align: center;
  padding: 24px;
  color: var(--color-muted);
  font-size: 14px;
}

.host-section {
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.host-controls {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.hint {
  font-size: 12px;
  color: var(--color-muted);
  text-align: center;
}

/* Waiting animation */
.waiting-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 20px 0;
}
.waiting-anim {
  display: flex;
  gap: 6px;
}
.dot-bounce {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--color-gold);
  animation: bounce 1.2s ease infinite;
}
@keyframes bounce {
  0%,
  80%,
  100% {
    transform: translateY(0);
  }
  40% {
    transform: translateY(-8px);
  }
}
.waiting-text {
  font-size: 14px;
  color: var(--color-muted);
}
</style>
