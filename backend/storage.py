"""
storage.py — JSON File Storage
================================
All game state lives in data/rooms.json

Schema per room:
{
  "ROOM_XXXX": {
    "config": {
      "game_type": "custom",
      "deck": ["...", "..."],
      "options": { "spyMode": true, "spectatorNoCard": true }
    },
    "status": "LOBBY",
    "created_at": 1712000000,
    "last_active": 1712000000,
    "players": {
      "user_uuid": {
        "name": "Player Name",
        "role": "HOST",
        "status": "ALIVE",
        "secret_card": null,
        "is_online": false,
        "joined_at": 1712000000
      }
    }
  }
}
"""

import json, os, time, threading
from pathlib import Path

DATA_DIR   = Path(__file__).parent / "data"
ROOMS_FILE = DATA_DIR / "rooms.json"


class Storage:
    def __init__(self):
        DATA_DIR.mkdir(exist_ok=True)
        self._lock  = threading.Lock()
        self._rooms: dict = {}

    # ── Persistence ───────────────────────────────────────────────────────────

    def load(self):
        if ROOMS_FILE.exists():
            try:
                with open(ROOMS_FILE, "r", encoding="utf-8") as f:
                    self._rooms = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._rooms = {}
        else:
            self._rooms = {}

    def _save(self):
        """Atomic write — safe from partial-write corruption."""
        tmp = ROOMS_FILE.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self._rooms, f, ensure_ascii=False, indent=2)
        os.replace(tmp, ROOMS_FILE)

    # ── Room CRUD ─────────────────────────────────────────────────────────────

    def get_room(self, room_id: str) -> dict | None:
        return self._rooms.get(room_id)

    def set_room(self, room_id: str, room: dict):
        with self._lock:
            self._rooms[room_id] = room
            self._save()

    def update_room(self, room_id: str, fields: dict):
        with self._lock:
            room = self._rooms.get(room_id)
            if not room:
                return
            room.update(fields)
            room["last_active"] = int(time.time())
            self._save()

    def delete_room(self, room_id: str):
        with self._lock:
            self._rooms.pop(room_id, None)
            self._save()

    # ── Player CRUD ───────────────────────────────────────────────────────────

    def add_player(self, room_id: str, user_id: str, player: dict):
        with self._lock:
            room = self._rooms.get(room_id)
            if not room:
                return
            room["players"][user_id] = player
            room["last_active"] = int(time.time())
            self._save()

    def get_player(self, room_id: str, user_id: str) -> dict | None:
        room = self._rooms.get(room_id)
        return room["players"].get(user_id) if room else None

    def update_player(self, room_id: str, user_id: str, fields: dict):
        with self._lock:
            room = self._rooms.get(room_id)
            if not room or user_id not in room["players"]:
                return
            room["players"][user_id].update(fields)
            room["last_active"] = int(time.time())
            self._save()

    def remove_player(self, room_id: str, user_id: str):
        with self._lock:
            room = self._rooms.get(room_id)
            if not room:
                return
            room["players"].pop(user_id, None)
            room["last_active"] = int(time.time())
            self._save()

    def set_online(self, room_id: str, user_id: str, online: bool):
        self.update_player(room_id, user_id, {"is_online": online})

    def set_all_cards(self, room_id: str, assignments: dict):
        with self._lock:
            room = self._rooms.get(room_id)
            if not room:
                return
            for uid, card in assignments.items():
                if uid in room["players"]:
                    room["players"][uid]["secret_card"] = card
                    room["players"][uid]["card_revealed"] = False  # reset on new deal
            room["last_active"] = int(time.time())
            self._save()

    # ── Cleanup ───────────────────────────────────────────────────────────────

    def cleanup_stale_rooms(self, max_idle_seconds: int = 7200) -> int:
        now   = int(time.time())
        stale = [
            rid for rid, r in self._rooms.items()
            if now - r.get("last_active", now) > max_idle_seconds
            and not any(p.get("is_online") for p in r["players"].values())
        ]
        with self._lock:
            for rid in stale:
                del self._rooms[rid]
            if stale:
                self._save()
        return len(stale)
