import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useGameStore = defineStore('game', () => {
  // ─── Identity (persisted in localStorage) ───────────────────────────
  const myId   = ref(localStorage.getItem('souldium_uid') || '')
  const myName = ref(localStorage.getItem('souldium_name') || '')

  function setIdentity(id, name) {
    myId.value   = id
    myName.value = name
    localStorage.setItem('souldium_uid',  id)
    localStorage.setItem('souldium_name', name)
  }

  // ─── Server-driven game state ────────────────────────────────────────
  /** Full room state as received from server */
  const roomState = ref(null)   // { config, status, players }
  const isConnected = ref(false)
  const connectionError = ref('')

  /** Update entire room state from a server push */
  function applyServerState(data) {
    roomState.value = data
  }

  // ─── Computed helpers ────────────────────────────────────────────────
  const roomId = computed(() => roomState.value?.roomId ?? '')
  const status = computed(() => roomState.value?.status ?? 'IDLE')   // IDLE | LOBBY | PLAYING | ENDED

  const players = computed(() => {
    if (!roomState.value?.players) return []
    return Object.entries(roomState.value.players).map(([id, p]) => ({ id, ...p }))
  })

  const activePlayers = computed(() =>
    players.value.filter(p => p.role !== 'SPECTATOR' && p.status === 'ALIVE')
  )

  const me = computed(() =>
    players.value.find(p => p.id === myId.value) ?? null
  )

  const isHost = computed(() => me.value?.role === 'HOST')
  const isSpectator = computed(() => me.value?.role === 'SPECTATOR')
  const isEliminated = computed(() => me.value?.status === 'OUT')

  const myCard = computed(() => me.value?.secret_card ?? null)

  // ─── Reset ───────────────────────────────────────────────────────────
  function resetRoom() {
    roomState.value    = null
    isConnected.value  = false
    connectionError.value = ''
  }

  return {
    // identity
    myId, myName, setIdentity,
    // connection
    isConnected, connectionError,
    // state
    roomState, applyServerState, resetRoom,
    // computed
    roomId, status, players, activePlayers,
    me, isHost, isSpectator, isEliminated, myCard,
  }
})
