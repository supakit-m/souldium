# Souldium Card Game

Party card game platform (Spyfall, Who Am I?, Werewolf, Custom).  
Server-driven: all logic lives in the backend. Frontend only renders.

## Project Structure

```
souldium/
├── backend/          ← FastAPI (Python)
│   ├── main.py           # HTTP routes + WebSocket handler
│   ├── game_logic.py     # ALL game rules — edit this to change the game
│   ├── storage.py        # JSON file "database"
│   ├── connection_manager.py  # WebSocket registry + state broadcaster
│   ├── requirements.txt
│   └── data/
│       └── rooms.json    # Live game state (auto-created)
└── frontend/         ← Vue 3 + Tailwind CSS v4
    ├── src/
    │   ├── views/        # Page components
    │   ├── components/   # Reusable UI components
    │   ├── stores/       # Pinia state (gameStore.js)
    │   ├── composables/  # useWebSocket.js
    │   └── router/       # Vue Router
    ├── package.json
    └── vite.config.js    # Includes proxy → backend:8000
```

---

## Quick Start

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

The Vite dev server proxies `/rooms` and `/ws` to `localhost:8000`  
so no CORS issues in development.

---

## How to Change Game Rules

**Only edit `backend/game_logic.py`** — the frontend never needs to change.

### Change cards / presets
Edit `GAME_PRESETS` at the top of `game_logic.py`.

### Change dealing logic
Edit `deal_cards()` in `game_logic.py`.  
Example — 2 spies instead of 1:
```python
spy_count   = 2
spy_indices = set(random.sample(range(len(recipients)), min(spy_count, len(recipients))))
for i, uid in enumerate(recipients):
    assignments[uid] = SPY_CARD if i in spy_indices else location
```

### Add a new action (e.g. "shuffle deck")
1. Add a message type in `main.py` → `handle_message()`
2. Call `await manager.broadcast_state(room_id)` at the end
3. Send `{ type: "shuffle_deck" }` from the frontend

---

## WebSocket Protocol

### Client → Server
| type | fields | who |
|------|--------|-----|
| `identify` | `name` | anyone |
| `start_game` | — | host |
| `deal_cards` / `redeal` | — | host |
| `eliminate` | `targetId` | host |
| `revive` | `targetId` | host |
| `change_role` | `targetId`, `role` | host |
| `kick` | `targetId` | host |
| `end_game` | — | host |
| `leave` | — | anyone |

### Server → Client
| type | payload |
|------|---------|
| `state_update` | `{ roomId, status, config, players }` |
| `error` | `{ message }` |
| `kicked` | — |
