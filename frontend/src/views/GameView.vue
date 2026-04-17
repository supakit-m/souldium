<template>
  <div class="page">
    <div class="page-inner">

      <!-- ── Top Bar ─────────────────────────────────────────── -->
      <div class="top-bar">
        <div class="room-info">
          <span class="room-label">{{ roomId }}</span>
          <span class="status-pill" :class="statusCls">{{ statusLabel }}</span>
        </div>
        <div class="top-actions">
          <button
            v-if="store.isHost"
            class="btn btn-ghost btn-sm"
            :class="{ active: viewMode === 'host' }"
            @click="viewMode = viewMode === 'host' ? 'player' : 'host'"
          >
            {{ viewMode === 'host' ? '👁 Host' : '🎮 Player' }}
          </button>
          <button class="btn btn-ghost btn-sm" @click="showMenu = true">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="5" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="12" cy="19" r="1"/></svg>
          </button>
        </div>
      </div>

      <!-- ── Connection banner ───────────────────────────────── -->
      <Transition name="fade">
        <div v-if="!store.isConnected" class="conn-banner">
          <span class="conn-dot" />
          {{ store.connectionError || 'กำลังเชื่อมต่อใหม่...' }}
        </div>
      </Transition>

      <!-- ══════════════════════════════════════════════════════ -->
      <!--   HOST VIEW                                            -->
      <!-- ══════════════════════════════════════════════════════ -->
      <template v-if="store.isHost && viewMode === 'host'">

        <!-- Stats row -->
        <div class="stats-row">
          <div class="stat-card">
            <span class="stat-num">{{ aliveCount }}</span>
            <span class="stat-label">ในเกม</span>
          </div>
          <div class="stat-card">
            <span class="stat-num">{{ outCount }}</span>
            <span class="stat-label">ออกแล้ว</span>
          </div>
          <div class="stat-card">
            <span class="stat-num">{{ spectatorCount }}</span>
            <span class="stat-label">ผู้ชม</span>
          </div>
        </div>

        <!-- Player list (host sees everyone's card) -->
        <section class="section">
          <p class="label">ผู้เล่นทั้งหมด · กดเพื่อจัดการ</p>
          <div class="player-list">
            <button
              v-for="p in store.players"
              :key="p.id"
              class="player-row-btn"
              :class="{ 'is-out': p.status === 'OUT' }"
              @click="openAction(p)"
            >
              <PlayerCard :player="p" :isMe="p.id === store.myId" :showCard="true" />
            </button>
          </div>
        </section>

        <!-- Host actions -->
        <div class="host-actions">
          <button class="btn btn-secondary btn-sm" @click="ws.redeal()">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>
            แจกใหม่
          </button>
          <button class="btn btn-danger btn-sm" @click="ws.endGame()">
            จบเกม
          </button>
        </div>

      </template>

      <!-- ══════════════════════════════════════════════════════ -->
      <!--   PLAYER VIEW                                          -->
      <!-- ══════════════════════════════════════════════════════ -->
      <template v-else>

        <!-- ── Who Am I mode ─────────────────────────────── -->
        <template v-if="isWhoAmI">

          <!-- Other players' cards (shown by default in whoami) -->
          <section class="section">
            <p class="label">การ์ดของผู้เล่นคนอื่น</p>
            <div class="whoami-grid">
              <div
                v-for="p in otherPlayers"
                :key="p.id"
                class="whoami-card"
                :class="{ 'is-out': p.status === 'OUT' }"
              >
                <div class="whoami-name-row">
                  <div class="mini-avatar" :class="`av-${p.role?.toLowerCase()}`">
                    {{ getInitials(p.name) }}
                  </div>
                  <span class="whoami-player-name">{{ p.name }}</span>
                  <StatusDot :online="p.is_online" :status="p.status" />
                </div>
                <!-- Revealed badge — shown to everyone when that player peeked -->
                <div v-if="p.card_revealed" class="peeked-badge">👀 เปิดการ์ดแล้ว</div>
                <div class="whoami-card-value">
                  {{ p.secret_card ?? '???' }}
                </div>
              </div>
            </div>
          </section>

          <hr class="divider" />

          <!-- My card (hidden by default — hold to peek) -->
          <section class="card-section">
            <p class="label">การ์ดของคุณ <span class="label-hint">(ห้ามดู!)</span></p>
            <div class="card-center">
              <SecretCard
                v-if="store.myCard"
                :card="store.myCard"
                :isEliminated="store.isEliminated"
                @revealed="onSelfRevealed"
              />
              <div v-else class="no-card-msg">
                <span>👁</span>
                <p>คุณเป็นผู้ชม ไม่ได้รับไพ่</p>
              </div>
            </div>
          </section>

        </template>

        <!-- ── Normal mode (Spyfall / Werewolf / Custom) ─── -->
        <template v-else>

          <!-- My card -->
          <section class="card-section">
            <p class="label">ไพ่ของคุณ</p>
            <div class="card-center">
              <SecretCard
                v-if="store.myCard"
                :card="store.myCard"
                :isEliminated="store.isEliminated"
              />
              <div v-else class="no-card-msg">
                <span>👁</span>
                <p>คุณเป็นผู้ชม ไม่ได้รับไพ่</p>
              </div>
            </div>
          </section>

          <hr class="divider" />

          <!-- Other players grid -->
          <section class="section">
            <div class="section-header">
              <p class="label">ผู้เล่นในห้อง</p>
              <span class="count-pill">{{ aliveCount }} คนในเกม</span>
            </div>
            <div class="players-mini-grid">
              <div
                v-for="p in otherPlayers"
                :key="p.id"
                class="mini-player"
                :class="{ 'is-out': p.status === 'OUT' }"
              >
                <div class="mini-avatar" :class="`av-${p.role?.toLowerCase()}`">
                  {{ getInitials(p.name) }}
                </div>
                <StatusDot :online="p.is_online" :status="p.status" />
                <span class="mini-name">{{ p.name }}</span>
                <span v-if="p.status === 'OUT'" class="mini-out">OUT</span>
              </div>
            </div>
          </section>

        </template>

        <!-- Eliminated self banner -->
        <Transition name="slide-up">
          <div v-if="store.isEliminated" class="eliminated-banner">
            <span>⚔</span>
            คุณออกจากเกมแล้ว — คุณสามารถดูเกมต่อได้
          </div>
        </Transition>

      </template>
    </div>

    <!-- ── Action Sheet (Host manage player) ──────────────── -->
    <Transition name="sheet">
      <div v-if="actionTarget" class="sheet-bg" @click.self="closeAction">
        <div class="sheet">
          <div class="sheet-handle" />
          <div class="sheet-player-info">
            <div class="sheet-avatar" :class="`av-${actionTarget.role?.toLowerCase()}`">
              {{ getInitials(actionTarget.name) }}
            </div>
            <div>
              <p class="sheet-name">{{ actionTarget.name }}</p>
              <p class="sheet-meta">
                ไพ่: <strong>{{ actionTarget.secret_card ?? 'ไม่มี' }}</strong>
              </p>
            </div>
          </div>
          <hr class="divider" style="margin: 12px 0" />
          <div class="sheet-actions">
            <button
              v-if="actionTarget.status === 'ALIVE'"
              class="btn btn-danger btn-full"
              @click="doEliminate"
            >
              ⚔ ออกจากเกม
            </button>
            <button
              v-else
              class="btn btn-secondary btn-full"
              @click="doRevive"
            >
              ↩ กลับเข้าเกม
            </button>

            <button
              v-if="actionTarget.role === 'PLAYER'"
              class="btn btn-ghost btn-full"
              @click="doChangeRole('SPECTATOR')"
            >
              เปลี่ยนเป็นผู้ชม
            </button>
            <button
              v-else-if="actionTarget.role === 'SPECTATOR'"
              class="btn btn-ghost btn-full"
              @click="doChangeRole('PLAYER')"
            >
              เปลี่ยนเป็นผู้เล่น
            </button>

            <button
              v-if="actionTarget.role !== 'HOST'"
              class="btn btn-ghost btn-full"
              style="color: var(--color-red);"
              @click="doKick"
            >
              นำออกจากห้อง
            </button>

            <button class="btn btn-ghost btn-full" @click="closeAction">ยกเลิก</button>
          </div>
        </div>
      </div>
    </Transition>

    <!-- ── Menu sheet ──────────────────────────────────────── -->
    <Transition name="sheet">
      <div v-if="showMenu" class="sheet-bg" @click.self="showMenu = false">
        <div class="sheet">
          <div class="sheet-handle" />
          <div class="sheet-actions">
            <button class="btn btn-ghost btn-full" @click="copyLink">
              🔗 คัดลอกลิงก์ห้อง
            </button>
            <button
              v-if="store.isHost"
              class="btn btn-secondary btn-full"
              @click="ws.redeal(); showMenu = false"
            >
              🔄 แจกไพ่ใหม่ทั้งหมด
            </button>
            <button
              v-if="store.isHost"
              class="btn btn-danger btn-full"
              @click="ws.endGame(); showMenu = false"
            >
              จบเกม
            </button>
            <button class="btn btn-ghost btn-full" @click="leaveGame" style="color:var(--color-red)">
              ออกจากห้อง
            </button>
            <button class="btn btn-ghost btn-full" @click="showMenu = false">ยกเลิก</button>
          </div>
        </div>
      </div>
    </Transition>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import PlayerCard  from '@/components/PlayerCard.vue'
import SecretCard  from '@/components/SecretCard.vue'
import StatusDot   from '@/components/StatusDot.vue'
import { useGameStore } from '@/stores/gameStore'
import { useWebSocket } from '@/composables/useWebSocket'

const route  = useRoute()
const router = useRouter()
const store  = useGameStore()
const ws     = useWebSocket()

const roomId    = computed(() => route.params.roomId)
const viewMode  = ref('player')   // 'player' | 'host'
const showMenu  = ref(false)
const actionTarget = ref(null)

// ── Computed ──────────────────────────────────────────────
const aliveCount     = computed(() => store.players.filter(p => p.status === 'ALIVE' && p.role !== 'SPECTATOR').length)
const outCount       = computed(() => store.players.filter(p => p.status === 'OUT').length)
const spectatorCount = computed(() => store.players.filter(p => p.role === 'SPECTATOR').length)
const otherPlayers   = computed(() => store.players.filter(p => p.id !== store.myId))
const isWhoAmI       = computed(() => store.roomState?.config?.game_type === 'whoami')

function onSelfRevealed() {
  ws.revealCard()
}

const statusLabel = computed(() => ({
  LOBBY:   'รอเริ่ม',
  PLAYING: 'กำลังเล่น',
  ENDED:   'จบแล้ว',
})[store.status] ?? store.status)

const statusCls = computed(() => ({
  LOBBY:   'pill-waiting',
  PLAYING: 'pill-playing',
  ENDED:   'pill-ended',
})[store.status] ?? '')

// ── Lifecycle ─────────────────────────────────────────────
onMounted(() => ws.connect(roomId.value))
onUnmounted(() => ws.cleanup())

// ── Helpers ───────────────────────────────────────────────
function getInitials(name = '') {
  return name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase()
}

function openAction(player) {
  if (!store.isHost) return
  actionTarget.value = player
}
function closeAction() { actionTarget.value = null }

function doEliminate() {
  ws.eliminate(actionTarget.value.id)
  closeAction()
}
function doRevive() {
  ws.revive(actionTarget.value.id)
  closeAction()
}
function doChangeRole(role) {
  ws.changeRole(actionTarget.value.id, role)
  closeAction()
}
function doKick() {
  ws.kickPlayer(actionTarget.value.id)
  closeAction()
}

function copyLink() {
  navigator.clipboard.writeText(`${location.origin}/join?room=${roomId.value}`)
  showMenu.value = false
}

function leaveGame() {
  ws.leaveRoom()
  router.push({ name: 'home' })
}
</script>

<style scoped>
.page { min-height: 100dvh; padding: 20px 16px 40px; position: relative; }
.page-inner { max-width: 480px; margin: 0 auto; display: flex; flex-direction: column; gap: 20px; }

/* Top bar */
.top-bar { display: flex; align-items: center; justify-content: space-between; }
.room-info { display: flex; align-items: center; gap: 10px; }
.room-label {
  font-family: var(--font-heading);
  font-size: 20px;
  font-weight: 800;
  letter-spacing: 0.1em;
  color: var(--color-gold);
}
.status-pill {
  font-size: 11px;
  font-weight: 600;
  font-family: var(--font-heading);
  padding: 3px 10px;
  border-radius: 99px;
  letter-spacing: 0.05em;
}
.pill-waiting { background: var(--color-gold-bg); color: var(--color-gold); border: 1px solid var(--color-gold-dim); }
.pill-playing { background: var(--color-green-bg); color: var(--color-green); border: 1px solid #1A3D25; }
.pill-ended   { background: var(--color-card); color: var(--color-muted); border: 1px solid var(--color-border); }

.top-actions { display: flex; gap: 8px; }

/* Connection */
.conn-banner {
  display: flex; align-items: center; gap: 8px;
  padding: 10px 14px;
  background: var(--color-gold-bg);
  border: 1px solid var(--color-gold-dim);
  border-radius: var(--radius-md);
  font-size: 13px; color: var(--color-gold);
}
.conn-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--color-gold);
  animation: pulse 1s ease infinite;
  flex-shrink: 0;
}
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.3} }

/* Stats */
.stats-row { display: grid; grid-template-columns: repeat(3,1fr); gap: 8px; }
.stat-card {
  display: flex; flex-direction: column; align-items: center; gap: 2px;
  padding: 14px 8px;
  background: var(--color-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
}
.stat-num   { font-size: 26px; font-weight: 800; font-family: var(--font-heading); color: var(--color-gold); line-height: 1; }
.stat-label { font-size: 11px; color: var(--color-muted); font-family: var(--font-heading); letter-spacing: 0.06em; }

/* Player list (host) */
.section { display: flex; flex-direction: column; gap: 10px; }
.section-header { display: flex; align-items: center; justify-content: space-between; }
.count-pill {
  font-size: 12px; padding: 2px 10px; border-radius: 99px;
  background: var(--color-card); border: 1px solid var(--color-border);
  color: var(--color-muted); font-family: var(--font-heading);
}

.player-list { display: flex; flex-direction: column; gap: 8px; }
.player-row-btn {
  all: unset; display: block; width: 100%; cursor: pointer; border-radius: var(--radius-md);
  transition: opacity 0.15s;
}
.player-row-btn:hover { opacity: 0.85; }
.player-row-btn.is-out { opacity: 0.5; }

/* Host actions */
.host-actions { display: flex; gap: 8px; justify-content: flex-end; }

/* Card section */
.card-section { display: flex; flex-direction: column; gap: 12px; }
.card-center { display: flex; justify-content: center; }
.no-card-msg {
  display: flex; flex-direction: column; align-items: center; gap: 8px;
  padding: 40px 20px;
  background: var(--color-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  color: var(--color-muted);
  font-size: 14px;
}
.no-card-msg span { font-size: 32px; }

/* Mini player grid */
.players-mini-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(64px, 1fr));
  gap: 10px;
}
.mini-player {
  display: flex; flex-direction: column; align-items: center; gap: 4px;
  padding: 10px 4px;
  background: var(--color-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  transition: opacity 0.2s;
  position: relative;
}
.mini-player.is-out { opacity: 0.45; }

.mini-avatar {
  width: 36px; height: 36px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-family: var(--font-heading); font-size: 12px; font-weight: 700;
}
.av-host      { background: #1C1710; color: var(--color-gold); border: 1px solid #3A2E10; }
.av-player    { background: #0D1F14; color: var(--color-green); border: 1px solid #1A3D25; }
.av-spectator { background: var(--color-surface); color: var(--color-muted); border: 1px solid var(--color-border); }

.mini-name {
  font-size: 11px; font-weight: 500;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 60px;
  text-align: center;
}
.mini-out {
  position: absolute; top: -6px; right: -6px;
  font-size: 9px; font-weight: 700; font-family: var(--font-heading);
  padding: 1px 5px; border-radius: 99px;
  background: var(--color-red-bg); color: var(--color-red);
  border: 1px solid #5A2020;
}

/* Eliminated banner */
.eliminated-banner {
  display: flex; align-items: center; gap: 10px;
  padding: 14px 16px;
  background: var(--color-red-bg);
  border: 1px solid #5A2020;
  border-radius: var(--radius-md);
  font-size: 14px; color: var(--color-red);
}

/* ── Bottom Sheet ──────────────────────────── */
.sheet-bg {
  position: fixed; inset: 0; z-index: 200;
  background: rgba(0,0,0,0.6);
  display: flex; align-items: flex-end; justify-content: center;
}
.sheet {
  background: var(--color-surface);
  border: 1px solid var(--color-border-hi);
  border-radius: 20px 20px 0 0;
  padding: 12px 16px 40px;
  width: 100%; max-width: 480px;
}
.sheet-handle {
  width: 36px; height: 4px;
  background: var(--color-border-hi);
  border-radius: 99px; margin: 0 auto 16px;
}
.sheet-player-info {
  display: flex; align-items: center; gap: 12px;
  padding: 12px 0;
}
.sheet-avatar {
  width: 48px; height: 48px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-family: var(--font-heading); font-size: 16px; font-weight: 700;
  flex-shrink: 0;
}
.sheet-name { font-size: 17px; font-weight: 600; margin-bottom: 4px; }
.sheet-meta { font-size: 13px; color: var(--color-muted); }
.sheet-meta strong { color: var(--color-text); }

.sheet-actions { display: flex; flex-direction: column; gap: 8px; }

/* Sheet transitions */
.sheet-enter-active { transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.sheet-leave-active { transition: all 0.2s ease; }
.sheet-enter-from .sheet, .sheet-leave-to .sheet { transform: translateY(100%); }
.sheet-enter-from, .sheet-leave-to { opacity: 0; }

/* ── Who Am I mode ─────────────────────────────────────── */
.label-hint {
  font-size: 10px;
  color: var(--color-red);
  font-family: var(--font-heading);
  letter-spacing: 0.05em;
  text-transform: none;
  font-weight: 500;
}

.whoami-grid {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.whoami-card {
  background: var(--color-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  transition: opacity 0.2s;
  position: relative;
}
.whoami-card.is-out { opacity: 0.45; }

.whoami-name-row {
  display: flex;
  align-items: center;
  gap: 8px;
}
.whoami-player-name {
  flex: 1;
  font-size: 14px;
  font-weight: 500;
}

.whoami-card-value {
  font-family: var(--font-heading);
  font-size: 20px;
  font-weight: 700;
  color: var(--color-gold);
  padding: 10px 0 4px;
  text-align: center;
  letter-spacing: 0.02em;
}

.peeked-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  font-weight: 600;
  font-family: var(--font-heading);
  padding: 3px 10px;
  border-radius: 99px;
  background: var(--color-red-bg);
  color: var(--color-red);
  border: 1px solid #5A2020;
  align-self: flex-start;
  letter-spacing: 0.04em;
}
</style>
