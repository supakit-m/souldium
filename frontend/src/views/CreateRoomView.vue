<template>
  <div class="page">
    <div class="page-inner">

      <!-- Header -->
      <div class="page-header">
        <button class="btn btn-ghost btn-sm" @click="router.push({ name: 'home' })">← กลับ</button>
        <h1 class="page-title">สร้างห้อง</h1>
      </div>

      <!-- Name -->
      <section class="section">
        <label class="label">ชื่อของคุณ</label>
        <input
          v-model="hostName"
          class="input"
          placeholder="ใส่ชื่อ..."
          maxlength="30"
          autofocus
        />
      </section>

      <!-- Deck builder -->
      <section class="section">
        <label class="label">ชุดไพ่</label>
        <DeckBuilder
          @update:deck="deck = $event"
          @update:options="deckOptions = $event"
          @update:gameType="gameType = $event"
        />
      </section>

      <!-- Error -->
      <Transition name="fade">
        <div v-if="error" class="error-banner">{{ error }}</div>
      </Transition>

      <!-- Create button -->
      <button
        class="btn btn-primary btn-full btn-lg"
        :disabled="!canCreate || loading"
        @click="createRoom"
      >
        <span v-if="loading">กำลังสร้าง...</span>
        <span v-else>🎮 สร้างห้อง</span>
      </button>

    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import DeckBuilder from '@/components/DeckBuilder.vue'
import { useGameStore } from '@/stores/gameStore'

const router      = useRouter()
const store       = useGameStore()
const hostName    = ref(store.myName || '')
const deck        = ref([])
const deckOptions = ref({})
const gameType    = ref('spyfall')
const loading     = ref(false)
const error       = ref('')

const canCreate = computed(() =>
  hostName.value.trim().length >= 1 && deck.value.length >= 1
)

const API = import.meta.env.VITE_API_URL ?? ""

async function createRoom() {
  if (!canCreate.value || loading.value) return
  loading.value = true
  error.value   = ''

  if (!store.myId) {
    store.setIdentity(crypto.randomUUID(), hostName.value.trim())
  } else {
    store.setIdentity(store.myId, hostName.value.trim())
  }

  try {
    const res = await fetch(`${API}/rooms`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host_id:   store.myId,
        host_name: store.myName,
        deck:      deck.value,
        options:   deckOptions.value,
        game_type: gameType.value,
      }),
    })
    if (!res.ok) {
      const data = await res.json()
      throw new Error(data.detail ?? 'เกิดข้อผิดพลาด')
    }
    const { roomId } = await res.json()
    router.push({ name: 'lobby', params: { roomId } })
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.page { min-height: 100dvh; padding: 20px 16px 60px; }
.page-inner { max-width: 480px; margin: 0 auto; display: flex; flex-direction: column; gap: 24px; }
.page-header { display: flex; align-items: center; gap: 12px; }
.page-title { font-family: var(--font-heading); font-size: 22px; font-weight: 800; margin: 0; }
.section { display: flex; flex-direction: column; gap: 10px; }
.error-banner {
  padding: 12px 14px;
  background: var(--color-red-bg);
  border: 1px solid #5A2020;
  border-radius: var(--radius-md);
  color: var(--color-red);
  font-size: 14px;
}
</style>
