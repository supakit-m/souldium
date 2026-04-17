<template>
  <div class="home">
    <!-- Background decoration -->
    <div class="bg-deco" aria-hidden="true">
      <div class="bg-ring ring-1" />
      <div class="bg-ring ring-2" />
      <div class="bg-grid" />
    </div>

    <div class="content">
      <!-- Logo -->
      <div class="logo-wrap">
        <div class="logo-icon">✦</div>
        <h1 class="logo-text">Souldium</h1>
        <p class="logo-sub">Card Game · Party</p>
      </div>

      <!-- Feature cards -->
      <div class="feature-grid">
        <div v-for="f in features" :key="f.title" class="feature-card">
          <span class="feat-icon">{{ f.icon }}</span>
          <span class="feat-title">{{ f.title }}</span>
          <span class="feat-desc">{{ f.desc }}</span>
        </div>
      </div>

      <!-- CTA buttons -->
      <div class="cta-wrap">
        <RouterLink to="/create" class="btn btn-primary btn-lg btn-full">
          สร้างห้องใหม่
        </RouterLink>
        <RouterLink to="/join" class="btn btn-secondary btn-lg btn-full">
          เข้าร่วมห้อง
        </RouterLink>
      </div>

      <!-- Supported games -->
      <div class="games-row">
        <span class="games-label">รองรับ</span>
        <span v-for="g in games" :key="g" class="game-pill">{{ g }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { RouterLink } from 'vue-router'

const features = [
  { icon: '🔄', title: 'Re-join ได้ทุกเมื่อ',  desc: 'รีเฟรชหน้าก็กลับมาได้ ไพ่ยังอยู่ครบ' },
  { icon: '📱', title: 'Mobile First',           desc: 'ออกแบบสำหรับถือโทรศัพท์เล่น' },
  { icon: '🎛️',  title: 'Server-Driven',         desc: 'Host ควบคุม Logic ทั้งหมดจากหลังบ้าน' },
]

const games = ['Spyfall', 'Who Am I?', 'Werewolf', 'Custom']
</script>

<style scoped>
.home {
  min-height: 100dvh;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
  padding: 24px 20px;
}

/* Background */
.bg-deco { position: absolute; inset: 0; pointer-events: none; }
.bg-ring {
  position: absolute;
  border-radius: 50%;
  border: 1px solid var(--color-border);
}
.ring-1 { width: 500px; height: 500px; top: -150px; right: -150px; }
.ring-2 { width: 300px; height: 300px; bottom: -100px; left: -100px; }
.bg-grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(var(--color-border) 1px, transparent 1px),
    linear-gradient(90deg, var(--color-border) 1px, transparent 1px);
  background-size: 40px 40px;
  opacity: 0.3;
  mask-image: radial-gradient(ellipse 70% 70% at 50% 50%, black, transparent);
}

/* Content */
.content {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 400px;
  display: flex;
  flex-direction: column;
  gap: 28px;
  animation: rise 0.6s cubic-bezier(0.22, 1, 0.36, 1) both;
}
@keyframes rise {
  from { opacity: 0; transform: translateY(24px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* Logo */
.logo-wrap { text-align: center; }
.logo-icon {
  font-size: 40px;
  color: var(--color-gold);
  display: block;
  margin-bottom: 8px;
  animation: spin 8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.logo-text {
  font-size: 42px;
  font-weight: 800;
  letter-spacing: -0.02em;
  margin: 0;
  background: linear-gradient(135deg, var(--color-gold) 0%, #fff8e1 50%, var(--color-gold) 100%);
  background-size: 200% auto;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: shimmer 3s linear infinite;
}
@keyframes shimmer { to { background-position: 200% center; } }

.logo-sub {
  font-size: 13px;
  color: var(--color-muted);
  font-family: var(--font-heading);
  letter-spacing: 0.15em;
  margin: 6px 0 0;
}

/* Features */
.feature-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}
.feature-card {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 12px 10px;
  background: var(--color-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  text-align: center;
}
.feat-icon  { font-size: 20px; }
.feat-title { font-size: 11px; font-weight: 600; font-family: var(--font-heading); color: var(--color-text); }
.feat-desc  { font-size: 10px; color: var(--color-muted); line-height: 1.4; }

/* CTA */
.cta-wrap { display: flex; flex-direction: column; gap: 10px; }

/* Games */
.games-row {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 6px;
}
.games-label { font-size: 11px; color: var(--color-muted); font-family: var(--font-heading); letter-spacing: 0.08em; }
.game-pill {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 99px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  color: var(--color-muted);
}
</style>
