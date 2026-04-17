<template>
  <div class="page">
    <div class="page-inner">

      <!-- Header -->
      <div class="page-header">
        <button class="btn btn-ghost btn-sm" @click="router.push({ name: 'home' })">← กลับ</button>
        <h1 class="page-title">เข้าร่วมห้อง</h1>
      </div>

      <!-- Room code -->
      <section class="section">
        <label class="label">รหัสห้อง</label>
        <input
          v-model="roomCode"
          class="input room-input"
          placeholder="XXXXXX"
          maxlength="6"
          autocapitalize="characters"
          autocomplete="off"
          spellcheck="false"
          @input="roomCode = roomCode.toUpperCase()"
        />
      </section>

      <!-- Name -->
      <section class="section">
        <label class="label">ชื่อของคุณ</label>
        <input
          v-model="playerName"
          class="input"
          placeholder="ใส่ชื่อ..."
          maxlength="30"
        />
      </section>

      <!-- Error -->
      <Transition name="fade">
        <div v-if="error" class="error-banner">{{ error }}</div>
      </Transition>

      <!-- Join button -->
      <button
        class="btn btn-primary btn-full btn-lg"
        :disabled="!canJoin || loading"
        @click="joinRoom"
      >
        <span v-if="loading">กำลังเข้าร่วม...</span>
        <span v-else>เข้าร่วม</span>
      </button>

    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useGameStore } from '@/stores/gameStore'

const route      = useRoute()
const router     = useRouter()
const store      = useGameStore()

const roomCode   = ref((route.query.room ?? '').toUpperCase())
const playerName = ref(store.myName || '')
const loading    = ref(false)
const error      = ref('')

const canJoin = computed(() =>
  roomCode.value.length >= 4 && playerName.value.trim().length >= 1
)
// ดึงค่าจาก Env ถ้าไม่มีให้ใช้ URL ปัจจุบันแบบ Dynamic
const API_BASE = import.meta.env.VITE_API_URL;

// ถ้าไม่มี Env ให้เดาจาก URL ปัจจุบัน (รองรับทั้ง http/https และ port 8000/80)
const API = API_BASE ?? `${window.location.protocol}//${window.location.hostname}${window.location.port ? ':' + window.location.port : ''}`;

async function joinRoom() {
  if (!canJoin.value || loading.value) return
  loading.value = true
  error.value   = ''

  if (!store.myId) {
    store.setIdentity(crypto.randomUUID(), playerName.value.trim())
  } else {
    store.setIdentity(store.myId, playerName.value.trim())
  }

  try {
    const res = await fetch(`${API}/rooms/${roomCode.value}/join`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id:   store.myId,
        user_name: store.myName,
      }),
    })
    if (!res.ok) {
      const data = await res.json()
      throw new Error(data.detail ?? 'ไม่พบห้อง หรือเกมเริ่มแล้ว')
    }
    router.push({ name: 'lobby', params: { roomId: roomCode.value } })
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
.room-input {
  font-family: var(--font-heading);
  font-size: 28px;
  font-weight: 800;
  letter-spacing: 0.2em;
  text-align: center;
  color: var(--color-gold);
}
.error-banner {
  padding: 12px 14px;
  background: var(--color-red-bg);
  border: 1px solid #5A2020;
  border-radius: var(--radius-md);
  color: var(--color-red);
  font-size: 14px;
}
</style>
