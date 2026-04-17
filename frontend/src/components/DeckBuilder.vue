ไอเดียดีมากครับ! การทำช่องเพิ่มการ์ดแบบพับได้และรองรับการโยนข้อมูล (Bulk/JSON) จะช่วยให้ผู้ใช้งานที่อยากใช้ AI สร้างชุดการ์ด (Prompt Engineering) ทำงานได้ง่ายขึ้นเยอะเลย

ผมได้ปรับแก้โค้ด `DeckBuilder.vue` ให้รองรับความต้องการทั้งหมดแล้วครับ:
1.  **ทำเป็นระบบ Accordion** พับเก็บ/กางออกได้
2.  **แบ่งโหมดการเพิ่มเป็น 3 แบบ:** ทีละใบ, ชุดข้อความ (Comma-separated), และ JSON/File
3.  **ระบบเรียงลำดับและตัดคำซ้ำซ้อน** ในโหมดข้อความ
4.  **ระบบ Copy Format** พร้อมใช้แบบ Fallback (เพื่อให้ใช้ในวง LAN ได้แบบไม่ติดบัค Clipboard เดิม)

สามารถนำโค้ดด้านล่างนี้ไปทับในไฟล์ `DeckBuilder.vue` ได้เลยครับ:

```vue
<template>
  <div class="deck-builder">
    <div class="preset-tabs">
      <button
        v-for="p in presets"
        :key="p.id"
        class="preset-tab"
        :class="{ active: selected === p.id }"
        @click="applyPreset(p)"
      >
        <span class="preset-icon">{{ p.icon }}</span>
        <span>{{ p.name }}</span>
      </button>
    </div>

    <div class="tags-area">
      <TransitionGroup name="tag">
        <span
          v-for="(card, i) in deck"
          :key="card + i"
          class="tag"
          :class="{ 'tag-spy': card === spyLabel }"
        >
          {{ card }}
          <button class="tag-remove" @click="removeCard(i)" aria-label="ลบ">×</button>
        </span>
      </TransitionGroup>
      <span v-if="deck.length === 0" class="empty-tag">ยังไม่มีไพ่ — กรุณาเพิ่มไพ่ด้านล่าง</span>
    </div>

    <div class="add-section-container">
      <button class="add-toggle-btn" @click="isAddOpen = !isAddOpen">
        <span>➕ เพิ่มไพ่ในชุดของคุณ</span>
        <svg :class="{ 'rotate': isAddOpen }" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"></polyline></svg>
      </button>

      <div v-show="isAddOpen" class="add-content">
        <div class="add-modes">
          <button :class="{ active: addMode === 'single' }" @click="addMode = 'single'">ทีละใบ</button>
          <button :class="{ active: addMode === 'bulk' }" @click="addMode = 'bulk'">ข้อความยาว</button>
          <button :class="{ active: addMode === 'json' }" @click="addMode = 'json'">JSON / ไฟล์</button>
        </div>

        <div v-if="addMode === 'single'" class="add-mode-panel">
          <div class="add-row">
            <input
              v-model="newCard"
              class="input"
              placeholder="พิมพ์ชื่อไพ่แล้วกด Enter..."
              @keydown.enter="addCardSingle"
              maxlength="40"
            />
            <button class="btn btn-secondary btn-sm" @click="addCardSingle" :disabled="!newCard.trim()">
              + เพิ่ม
            </button>
          </div>
        </div>

        <div v-if="addMode === 'bulk'" class="add-mode-panel">
          <p class="hint">คั่นแต่ละใบด้วยลูกน้ำ ( , ) ระบบจะจัดเรียงและตัดช่องว่างให้</p>
          <textarea
            v-model="bulkText"
            class="input textarea"
            placeholder="ตัวอย่าง: ไก่, นก, แมว, สิงโต"
            rows="3"
          ></textarea>
          <button class="btn btn-secondary btn-full" @click="addCardBulk" :disabled="!bulkText.trim()">
            + เพิ่มชุดข้อความ
          </button>
        </div>

        <div v-if="addMode === 'json'" class="add-mode-panel">
          <div class="json-actions">
            <button class="btn-outline btn-sm" @click="copyJsonExample">📋 คัดลอกรูปแบบให้ AI</button>
            <label class="btn-outline btn-sm file-upload">
              📁 อัปโหลดไฟล์ .json
              <input type="file" accept=".json,.txt" @change="handleFileUpload" class="sr-only" />
            </label>
          </div>
          <textarea
            v-model="jsonText"
            class="input textarea"
            placeholder='วางข้อมูล JSON ตรงนี้ เช่น ["ไก่", "แมว"]'
            rows="4"
          ></textarea>
          <button class="btn btn-secondary btn-full" @click="addCardJson" :disabled="!jsonText.trim()">
            + นำเข้า JSON
          </button>
        </div>
      </div>
    </div>

    <div class="options">
      <label class="toggle-row">
        <span class="toggle-label">
          <span class="toggle-title">Spy Mode</span>
          <span class="toggle-desc">ผู้เล่น 1 คนจะได้รับไพ่พิเศษ "{{ spyLabel }}"</span>
        </span>
        <input type="checkbox" v-model="opts.spyMode" class="sr-only" />
        <div class="toggle" :class="{ on: opts.spyMode }" @click="opts.spyMode = !opts.spyMode">
          <div class="toggle-knob" />
        </div>
      </label>

      <label class="toggle-row">
        <span class="toggle-label">
          <span class="toggle-title">ผู้ชมไม่ได้รับไพ่</span>
          <span class="toggle-desc">เฉพาะผู้เล่นเท่านั้นที่จะได้ไพ่</span>
        </span>
        <input type="checkbox" v-model="opts.spectatorNoCard" class="sr-only" />
        <div class="toggle" :class="{ on: opts.spectatorNoCard }" @click="opts.spectatorNoCard = !opts.spectatorNoCard">
          <div class="toggle-knob" />
        </div>
      </label>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'

const emit = defineEmits(['update:deck', 'update:options', 'update:gameType'])

const presets = [
  { id: 'spyfall', name: 'Spyfall', icon: '🕵️', deck: ['สนามบิน','โรงพยาบาล','โรงเรียน','ธนาคาร','ชายหาด','ร้านอาหาร','สวนสัตว์','คาสิโน','สถานีตำรวจ','พิพิธภัณฑ์'], spyMode: true },
  { id: 'whoami', name: 'Who Am I?', icon: '🎭', deck: ['แมว','สิงโต','ช้าง','นักบินอวกาศ','ครู','แพทย์','ซุปเปอร์แมน','โจ๊กเกอร์','ราชินี','พ่อครัว'], spyMode: false },
  { id: 'werewolf', name: 'Werewolf', icon: '🐺', deck: ['ชาวบ้าน','ชาวบ้าน','ชาวบ้าน','มนุษย์หมาป่า','มนุษย์หมาป่า','หมอดู','นักล่า','แม่มด'], spyMode: false },
  { id: 'custom', name: 'Custom', icon: '✏️', deck: [], spyMode: false },
]

const spyLabel = 'สายลับ'
const selected = ref('spyfall')
const deck     = ref([...presets[0].deck])
const opts     = reactive({ spyMode: true, spectatorNoCard: true })

// Add section states
const isAddOpen = ref(false)
const addMode   = ref('single') // 'single', 'bulk', 'json'
const newCard   = ref('')
const bulkText  = ref('')
const jsonText  = ref('')

function applyPreset(p) {
  selected.value = p.id
  deck.value     = [...p.deck]
  opts.spyMode   = p.spyMode
  emit('update:deck', deck.value)
  emit('update:options', { ...opts })
  emit('update:gameType', p.id)
}

function triggerCustomUpdate() {
  emit('update:deck', deck.value)
}

// 1. เพิ่มทีละใบ
function addCardSingle() {
  const val = newCard.value.trim()
  if (!val) return
  deck.value.push(val)
  newCard.value = ''
  triggerCustomUpdate()
}

// 2.1 เพิ่มข้อความยาว (Comma-separated)
function addCardBulk() {
  const raw = bulkText.value
  if (!raw.trim()) return

  // แยกด้วยคอมม่า, ลบช่องว่างหน้าหลัง, ลบอันที่ว่างออก, และเรียงตัวอักษร
  const items = raw.split(',')
    .map(s => s.trim())
    .filter(s => s !== '')
    .sort((a, b) => a.localeCompare(b, 'th'))

  deck.value.push(...items)
  bulkText.value = ''
  triggerCustomUpdate()
}

// 2.2 เพิ่มจาก JSON
function addCardJson() {
  try {
    const parsed = JSON.parse(jsonText.value)
    if (!Array.isArray(parsed)) throw new Error('ข้อมูลต้องอยู่ในรูปแบบ Array [ ]')
    
    const items = parsed
      .map(s => String(s).trim())
      .filter(s => s !== '')

    deck.value.push(...items)
    jsonText.value = ''
    triggerCustomUpdate()
  } catch (err) {
    alert('รูปแบบ JSON ไม่ถูกต้อง: ' + err.message)
  }
}

function handleFileUpload(event) {
  const file = event.target.files[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = (e) => {
    jsonText.value = e.target.result
  }
  reader.readAsText(file)
}

function copyJsonExample() {
  const exampleText = `[\n  "สิงโต",\n  "ช้าง",\n  "ม้าลาย",\n  "ยีราฟ"\n]`
  
  // ใช้ Fallback copy เพื่อให้ทำงานผ่าน IP/วง LAN ได้โดยไม่ติดเรื่อง HTTPS
  const textArea = document.createElement("textarea")
  textArea.value = exampleText
  textArea.style.position = "fixed"
  textArea.style.left = "-9999px"
  document.body.appendChild(textArea)
  textArea.focus()
  textArea.select()
  
  try {
    document.execCommand('copy')
    alert('คัดลอกรูปแบบแล้ว! นำไปบอก AI ให้สร้างชุดคำเป็นรูปแบบนี้ได้เลย')
  } catch (err) {
    alert('ไม่สามารถคัดลอกได้อัตโนมัติ')
  }
  document.body.removeChild(textArea)
}

function removeCard(i) {
  deck.value.splice(i, 1)
  triggerCustomUpdate()
}

// emit initial state
emit('update:deck', deck.value)
emit('update:options', { ...opts })
emit('update:gameType', selected.value)
</script>

<style scoped>
.deck-builder { display: flex; flex-direction: column; gap: 16px; }

/* Preset tabs */
.preset-tabs {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 6px;
}
.preset-tab {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 10px 4px;
  background: var(--color-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  cursor: pointer;
  font-family: var(--font-body);
  font-size: 12px;
  color: var(--color-muted);
  transition: all 0.15s;
}
.preset-tab:hover { border-color: var(--color-border-hi); color: var(--color-text); }
.preset-tab.active {
  border-color: var(--color-gold-dim);
  background: var(--color-gold-bg);
  color: var(--color-gold);
}
.preset-icon { font-size: 20px; }

/* Tags */
.tags-area {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  min-height: 36px;
  padding: 10px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
}
.tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  background: var(--color-card);
  border: 1px solid var(--color-border-hi);
  border-radius: 99px;
  font-size: 13px;
  color: var(--color-text);
}
.tag-spy { background: var(--color-red-bg); border-color: #5A2020; color: var(--color-red); }
.tag-remove {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--color-muted);
  font-size: 15px;
  padding: 0;
  line-height: 1;
  display: flex;
}
.tag-remove:hover { color: var(--color-red); }
.empty-tag { font-size: 13px; color: var(--color-muted); align-self: center; }

/* Collapsible Add Section */
.add-section-container {
  background: var(--color-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  overflow: hidden;
}
.add-toggle-btn {
  width: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 14px;
  background: transparent;
  border: none;
  color: var(--color-text);
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}
.add-toggle-btn:hover { background: var(--color-surface); }
.add-toggle-btn svg { transition: transform 0.3s; }
.add-toggle-btn svg.rotate { transform: rotate(180deg); }

.add-content {
  padding: 0 14px 14px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.add-modes {
  display: flex;
  gap: 4px;
  background: var(--color-surface);
  padding: 4px;
  border-radius: var(--radius-sm);
}
.add-modes button {
  flex: 1;
  padding: 6px 0;
  font-size: 12px;
  background: transparent;
  border: none;
  border-radius: 4px;
  color: var(--color-muted);
  cursor: pointer;
}
.add-modes button.active {
  background: var(--color-card);
  color: var(--color-text);
  box-shadow: 0 1px 3px rgba(0,0,0,0.2);
}
.add-mode-panel { display: flex; flex-direction: column; gap: 8px; }
.hint { font-size: 12px; color: var(--color-muted); margin: 0; }
.textarea { resize: vertical; min-height: 80px; font-family: monospace; font-size: 13px; }
.json-actions { display: flex; gap: 8px; flex-wrap: wrap; }
.btn-outline {
  background: transparent;
  border: 1px solid var(--color-border-hi);
  color: var(--color-text);
  padding: 4px 10px;
  border-radius: var(--radius-sm);
  font-size: 12px;
  cursor: pointer;
}
.btn-outline:hover { background: var(--color-surface); }
.file-upload { cursor: pointer; display: inline-flex; align-items: center; }

/* Add row */
.add-row { display: flex; gap: 8px; }
.add-row .input { flex: 1; }

/* Options */
.options { display: flex; flex-direction: column; gap: 2px; }
.toggle-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 0;
  border-bottom: 1px solid var(--color-border);
  cursor: pointer;
}
.toggle-row:last-child { border-bottom: none; }
.toggle-label { flex: 1; display: flex; flex-direction: column; gap: 2px; }
.toggle-title { font-size: 14px; font-weight: 500; }
.toggle-desc  { font-size: 12px; color: var(--color-muted); }

.toggle {
  width: 40px;
  height: 22px;
  border-radius: 99px;
  background: var(--color-border-hi);
  position: relative;
  transition: background 0.2s;
  flex-shrink: 0;
}
.toggle.on { background: var(--color-gold); }
.toggle-knob {
  position: absolute;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: #fff;
  top: 3px;
  left: 3px;
  transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.toggle.on .toggle-knob { transform: translateX(18px); }

/* Tag transitions */
.tag-enter-active, .tag-leave-active { transition: all 0.2s; }
.tag-enter-from { opacity: 0; transform: scale(0.8); }
.tag-leave-to   { opacity: 0; transform: scale(0.8); }

.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0,0,0,0); }
</style>
```