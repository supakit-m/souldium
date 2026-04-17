"""
connection_manager.py — WebSocket Connection Manager
======================================================
Tracks live connections and broadcasts personalised state.

Visibility rules for secret_card:
  - HOST     → sees everyone's card (for the management panel)
  - PLAYER   → sees only their own card
  - SPECTATOR → sees no cards
"""

import json, logging
from fastapi import WebSocket
from storage import Storage

log = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self, db: Storage):
        self.db = db
        # { room_id: { user_id: WebSocket } }
        self._connections: dict[str, dict[str, WebSocket]] = {}

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    async def connect(self, ws: WebSocket, room_id: str, user_id: str):
        await ws.accept()
        self._connections.setdefault(room_id, {})[user_id] = ws
        log.info(f"[{room_id}] {user_id} connected")

    def disconnect(self, room_id: str, user_id: str):
        self._connections.get(room_id, {}).pop(user_id, None)
        log.info(f"[{room_id}] {user_id} disconnected")

    def get_ws(self, room_id: str, user_id: str):
        return self._connections.get(room_id, {}).get(user_id)

    # ── Broadcasting ──────────────────────────────────────────────────────────

    async def send_state(self, ws: WebSocket, room_id: str, user_id: str):
        payload = self._build_state(room_id, user_id)
        if payload:
            await ws.send_text(json.dumps({"type": "state_update", "data": payload}))

    async def broadcast_state(self, room_id: str):
        dead = []
        for uid, ws in list(self._connections.get(room_id, {}).items()):
            payload = self._build_state(room_id, uid)
            if payload is None:
                continue
            try:
                await ws.send_text(json.dumps({"type": "state_update", "data": payload}))
            except Exception:
                dead.append(uid)
        for uid in dead:
            self.disconnect(room_id, uid)

    async def send_error(self, ws: WebSocket, message: str):
        await ws.send_text(json.dumps({"type": "error", "message": message}))

    # ── State builder ─────────────────────────────────────────────────────────

    def _build_state(self, room_id: str, viewer_id: str) -> dict | None:
        """
        Returns the state object for state_update.data.

        Visibility rules by game_type:
          whoami  → everyone sees ALL other players' cards (that's the game),
                    but also knows who has already peeked at their own card
          default → HOST sees everyone's card; players see only their own
        """
        room = self.db.get_room(room_id)
        if not room:
            return None

        viewer = room["players"].get(viewer_id)
        if not viewer:
            return None

        is_host    = viewer.get("role") == "HOST"
        game_type  = room["config"].get("game_type", "custom")
        is_whoami  = game_type == "whoami"

        players_out = {}
        for uid, p in room["players"].items():
            if is_whoami:
                # In whoami: see everyone's card EXCEPT your own
                show_card = uid != viewer_id
            else:
                # Normal: host sees all, others see only own
                show_card = is_host or uid == viewer_id

            players_out[uid] = {
                "name":          p["name"],
                "role":          p["role"],
                "status":        p["status"],
                "is_online":     p["is_online"],
                "secret_card":   p.get("secret_card") if show_card else None,
                "card_revealed": p.get("card_revealed", False),
            }

        return {
            "roomId":  room_id,
            "status":  room["status"],
            "config":  room["config"],
            "players": players_out,
        }
