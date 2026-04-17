import { ref, onUnmounted } from 'vue'
import { useGameStore } from '@/stores/gameStore'
import { useRouter } from 'vue-router'

const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';

// 2. สร้าง URL พื้นฐาน โดยบังคับให้มี /ws เสมอ
// ถ้ามี VITE_WS_URL ใน .env ให้ใช้ตัวนั้น แต่ถ้าไม่มี ให้ใช้ URL ของเครื่องปัจจุบัน + /ws
const WS_BASE = import.meta.env.VITE_WS_URL || `${protocol}//${window.location.host}/ws`;

export function useWebSocket() {
  const store  = useGameStore()
  const router = useRouter()

  const ws          = ref(null)
  const retryCount  = ref(0)
  const MAX_RETRY   = 5
  let retryTimer    = null

  function connect(roomId) {
    if (!store.myId || !roomId) return
    cleanup()

    const url = `${WS_BASE}/${roomId}/${store.myId}`
    ws.value  = new WebSocket(url)

    ws.value.onopen = () => {
      store.isConnected    = true
      store.connectionError = ''
      retryCount.value      = 0
      // Identify to server on connect
      send({ type: 'identify', name: store.myName })
    }

    ws.value.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data)
        handleMessage(msg, roomId)
      } catch (e) {
        console.error('[WS] Parse error', e)
      }
    }

    ws.value.onerror = () => {
      store.connectionError = 'เกิดข้อผิดพลาดในการเชื่อมต่อ'
    }

    ws.value.onclose = () => {
      store.isConnected = false
      scheduleRetry(roomId)
    }
  }

  function handleMessage(msg, roomId) {
    switch (msg.type) {
      case 'state_update':
        store.applyServerState({ roomId, ...msg.data })
        // Navigate based on game status
        if (msg.data.status === 'PLAYING') {
          router.push({ name: 'game', params: { roomId } })
        } else if (msg.data.status === 'LOBBY') {
          router.push({ name: 'lobby', params: { roomId } })
        }
        break

      case 'error':
        store.connectionError = msg.message ?? 'เกิดข้อผิดพลาด'
        break

      case 'kicked':
        cleanup()
        store.resetRoom()
        router.push({ name: 'home' })
        break

      default:
        console.warn('[WS] Unknown message type:', msg.type)
    }
  }

  function send(payload) {
    if (ws.value?.readyState === WebSocket.OPEN) {
      ws.value.send(JSON.stringify(payload))
    }
  }

  function scheduleRetry(roomId) {
    if (retryCount.value >= MAX_RETRY) {
      store.connectionError = 'ไม่สามารถเชื่อมต่อได้ กรุณารีเฟรชหน้าใหม่'
      return
    }
    const delay = Math.min(1000 * 2 ** retryCount.value, 10000)
    retryCount.value++
    retryTimer = setTimeout(() => connect(roomId), delay)
  }

  function cleanup() {
    clearTimeout(retryTimer)
    if (ws.value) {
      ws.value.onclose = null   // prevent retry loop on manual close
      ws.value.close()
      ws.value = null
    }
  }

  // ─── High-level actions (sent to server) ───────────────────────────
  const actions = {
    startGame:  ()               => send({ type: 'start_game' }),
    dealCards:  ()               => send({ type: 'deal_cards' }),
    redeal:     ()               => send({ type: 'redeal' }),
    eliminate:  (targetId)       => send({ type: 'eliminate', targetId }),
    revive:     (targetId)       => send({ type: 'revive',    targetId }),
    changeRole: (targetId, role) => send({ type: 'change_role', targetId, role }),
    kickPlayer: (targetId)       => send({ type: 'kick', targetId }),
    endGame:    ()               => send({ type: 'end_game' }),
    leaveRoom:  ()               => { send({ type: 'leave' }); cleanup(); store.resetRoom() },
    revealCard: ()               => send({ type: 'reveal_card' }),
  }

  onUnmounted(cleanup)

  return { connect, send, cleanup, ...actions, ws, retryCount }
}
