<template>
  <div class="secret-card-wrap">
    <!-- The card itself -->
    <div
      class="secret-card"
      :class="{ revealed, eliminated: isEliminated }"
      @pointerdown="startHold"
      @pointerup="stopHold"
      @pointerleave="stopHold"
      @contextmenu.prevent
    >
      <!-- Back face (default) -->
      <div class="face face-back" :class="{ hidden: revealed }">
        <div class="card-pattern">
          <span v-for="n in 9" :key="n" class="pip">✦</span>
        </div>
        <div class="hold-label">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 11V6a2 2 0 0 0-2-2v0a2 2 0 0 0-2 2v0M14 10V4a2 2 0 0 0-2-2v0a2 2 0 0 0-2 2v0m0 0V9M10 4v6M6 12v-1a2 2 0 0 1 2-2v0"/><path d="M6 11v5l1 3h6l2-2V9.5"/></svg>
          กดค้างเพื่อดู
        </div>
      </div>

      <!-- Front face -->
      <div class="face face-front" :class="{ hidden: !revealed }">
        <div v-if="isEliminated" class="eliminated-label">OUT</div>
        <div class="card-value">{{ cardText }}</div>
        <div class="card-corner top-left">{{ cardText?.[0] ?? '?' }}</div>
        <div class="card-corner bottom-right">{{ cardText?.[0] ?? '?' }}</div>
      </div>

      <!-- Hold progress ring -->
      <svg class="progress-ring" viewBox="0 0 100 100" :class="{ active: holding }">
        <circle class="ring-bg" cx="50" cy="50" r="44" />
        <circle
          class="ring-fill"
          cx="50" cy="50" r="44"
          :style="{ strokeDashoffset: dashOffset }"
        />
      </svg>
    </div>

    <p class="hint-text">
      <template v-if="isEliminated">คุณออกจากเกมแล้ว</template>
      <template v-else-if="revealed">ปล่อยมือเพื่อซ่อน</template>
      <template v-else>กดค้างไว้เพื่อดูไพ่ของคุณ</template>
    </p>
  </div>
</template>

<script setup>
import { ref, computed, onUnmounted } from 'vue'

const props = defineProps({
  card:        { type: String, default: '' },
  isEliminated: { type: Boolean, default: false },
})

const emit = defineEmits(['revealed'])

const HOLD_DURATION = 600  // ms

const holding   = ref(false)
const revealed  = ref(false)
const progress  = ref(0)  // 0–1

const cardText = computed(() => props.card || '?')

// SVG ring: circumference = 2π × 44 ≈ 276.46
const CIRCUM   = 2 * Math.PI * 44
const dashOffset = computed(() => CIRCUM * (1 - progress.value))

let rafId   = null
let startTs = null

function startHold() {
  if (props.isEliminated) return
  if (revealed.value) { revealed.value = false; return }
  holding.value = true
  startTs = performance.now()
  rafId = requestAnimationFrame(tick)
}

function tick(now) {
  const elapsed = now - startTs
  progress.value = Math.min(elapsed / HOLD_DURATION, 1)
  if (progress.value < 1) {
    rafId = requestAnimationFrame(tick)
  } else {
    revealed.value = true
    holding.value  = false
    progress.value = 0
    emit('revealed')
  }
}

function stopHold() {
  if (revealed.value) return
  holding.value  = false
  progress.value = 0
  cancelAnimationFrame(rafId)
}

onUnmounted(() => cancelAnimationFrame(rafId))
</script>

<style scoped>
.secret-card-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.secret-card {
  position: relative;
  width: 180px;
  aspect-ratio: 2/3;
  border-radius: 16px;
  border: 1.5px solid var(--color-border-hi);
  background: var(--color-card);
  cursor: pointer;
  -webkit-tap-highlight-color: transparent;
  user-select: none;
  overflow: hidden;
  transition: border-color 0.2s, box-shadow 0.2s;
}
.secret-card:active { transform: scale(0.98); }
.secret-card.revealed {
  border-color: var(--color-gold);
  box-shadow: 0 0 0 1px var(--color-gold-dim), 0 8px 32px color-mix(in srgb, var(--color-gold) 15%, transparent);
}
.secret-card.eliminated {
  border-color: #5A2020;
  opacity: 0.7;
}

/* Faces */
.face {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 16px;
  transition: opacity 0.25s;
}
.face.hidden { opacity: 0; pointer-events: none; }

/* Back */
.face-back { background: var(--color-card); }

.card-pattern {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  opacity: 0.08;
}
.pip {
  font-size: 18px;
  color: var(--color-gold);
  text-align: center;
}

.hold-label {
  position: absolute;
  bottom: 20px;
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  color: var(--color-muted);
  font-family: var(--font-heading);
  letter-spacing: 0.05em;
}

/* Front */
.face-front { background: linear-gradient(160deg, #1E1E22 0%, #16161A 100%); }

.card-value {
  font-family: var(--font-heading);
  font-size: clamp(16px, 5vw, 22px);
  font-weight: 700;
  color: var(--color-gold);
  text-align: center;
  word-break: break-word;
  padding: 0 8px;
}

.card-corner {
  position: absolute;
  font-family: var(--font-heading);
  font-size: 13px;
  font-weight: 600;
  color: var(--color-gold-dim);
  line-height: 1;
}
.top-left    { top: 10px; left: 12px; }
.bottom-right { bottom: 10px; right: 12px; transform: rotate(180deg); }

.eliminated-label {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%) rotate(-20deg);
  font-family: var(--font-heading);
  font-size: 36px;
  font-weight: 800;
  color: var(--color-red);
  opacity: 0.25;
  pointer-events: none;
}

/* Progress ring */
.progress-ring {
  position: absolute;
  inset: -4px;
  width: calc(100% + 8px);
  height: calc(100% + 8px);
  opacity: 0;
  transition: opacity 0.1s;
  pointer-events: none;
}
.progress-ring.active { opacity: 1; }

.ring-bg {
  fill: none;
  stroke: var(--color-border);
  stroke-width: 3;
}
.ring-fill {
  fill: none;
  stroke: var(--color-gold);
  stroke-width: 3;
  stroke-linecap: round;
  stroke-dasharray: 276.46;
  transform: rotate(-90deg);
  transform-origin: center;
  transition: stroke-dashoffset 0.05s linear;
}

/* Hint */
.hint-text {
  font-size: 12px;
  color: var(--color-muted);
  font-family: var(--font-heading);
  letter-spacing: 0.04em;
}
</style>
