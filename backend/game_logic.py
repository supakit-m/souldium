"""
game_logic.py — Server-side Game Logic
=========================================
All game rules live here. Frontend only renders what we send.

To add a new game type or change rules → edit this file only.
"""

import random, time, string
from storage import Storage

# ─────────────────────────────────────────────────────────────────────────────
# Built-in presets — edit freely, no frontend changes needed
# ─────────────────────────────────────────────────────────────────────────────
GAME_PRESETS: dict = {
    "spyfall": {
        "name": "Spyfall",
        "deck": [
            "สนามบิน", "โรงพยาบาล", "โรงเรียน", "ธนาคาร", "ชายหาด",
            "ร้านอาหาร", "สวนสัตว์", "คาสิโน", "สถานีตำรวจ", "พิพิธภัณฑ์",
            "โรงแรม", "ตลาด", "สวนสนุก", "ท่าเรือ", "ป่า",
        ],
        "options": {"spyMode": True, "spectatorNoCard": True},
    },
    "whoami": {
        "name": "Who Am I?",
        "deck": [
            "แมว", "สิงโต", "ช้าง", "นักบินอวกาศ", "ครู",
            "แพทย์", "ซุปเปอร์แมน", "โจ๊กเกอร์", "ราชินี", "พ่อครัว",
            "หุ่นยนต์", "โจรสลัด", "นักเวทมนตร์", "นินจา", "ไวกิ้ง",
        ],
        "options": {"spyMode": False, "spectatorNoCard": True},
    },
    "werewolf": {
        "name": "Werewolf",
        "deck": [
            "ชาวบ้าน", "ชาวบ้าน", "ชาวบ้าน", "ชาวบ้าน",
            "มนุษย์หมาป่า", "มนุษย์หมาป่า",
            "หมอดู", "นักล่า", "แม่มด", "ยาม",
        ],
        "options": {"spyMode": False, "spectatorNoCard": True},
    },
    "custom": {
        "name": "Custom",
        "deck": [],
        "options": {"spyMode": False, "spectatorNoCard": True},
    },
}

SPY_CARD = "สายลับ"


class GameLogic:
    def __init__(self, db: Storage):
        self.db = db

    # ── Create room ───────────────────────────────────────────────────────────

    def create_room(self, host_id: str, host_name: str, deck: list,
                    options: dict, game_type: str = "custom") -> str:
        room_id = self._gen_room_id()
        now     = int(time.time())
        self.db.set_room(room_id, {
            "config": {"game_type": game_type, "deck": deck, "options": options},
            "status": "LOBBY",
            "created_at": now,
            "last_active": now,
            "players": {
                host_id: {
                    "name": host_name,
                    "role": "HOST",
                    "status": "ALIVE",
                    "secret_card": None,
                    "is_online": False,
                    "joined_at": now,
                }
            },
        })
        return room_id

    # ── Join / re-join ────────────────────────────────────────────────────────

    def join_room(self, room_id: str, user_id: str, user_name: str) -> dict:
        room = self.db.get_room(room_id)
        if not room:
            return {"error": "Room not found"}

        if user_id in room["players"]:
            self.db.update_player(room_id, user_id, {"name": user_name})
            return {"ok": True, "rejoined": True}

        if room["status"] != "LOBBY":
            return {"error": "Game already started"}

        self.db.add_player(room_id, user_id, {
            "name": user_name,
            "role": "PLAYER",
            "status": "ALIVE",
            "secret_card": None,
            "is_online": False,
            "joined_at": int(time.time()),
        })
        return {"ok": True, "rejoined": False}

    # ── Start game ────────────────────────────────────────────────────────────

    def start_game(self, room_id: str) -> dict:
        room = self.db.get_room(room_id)
        if not room:
            return {"error": "Room not found"}

        eligible = [
            uid for uid, p in room["players"].items()
            if p["role"] in ("HOST", "PLAYER") and p["status"] == "ALIVE"
        ]
        if len(eligible) < 0:
            return {"error": "ต้องมีผู้เล่นอย่างน้อย 2 คน"}

        self.db.update_room(room_id, {"status": "PLAYING"})
        self.deal_cards(room_id)
        return {"ok": True}

    # ── Deal cards ────────────────────────────────────────────────────────────

    def deal_cards(self, room_id: str):
        """
        All dealing rules live here. Change this to change the game.

        spyMode=True  → everyone gets the SAME location; one random player
                         gets SPY_CARD ("สายลับ") instead
        spyMode=False → each player gets a unique card from the shuffled deck
                         (wraps around if players > deck size)
        spectatorNoCard=True → SPECTATORs are skipped
        """
        room    = self.db.get_room(room_id)
        config  = room["config"]
        deck    = list(config["deck"])
        opts    = config.get("options", {})
        spy_mode          = opts.get("spyMode", False)
        spectator_no_card = opts.get("spectatorNoCard", True)

        if not deck:
            return

        recipients = [
            uid for uid, p in room["players"].items()
            if not (spectator_no_card and p["role"] == "SPECTATOR")
        ]
        if not recipients:
            return

        assignments = {uid: None for uid in room["players"]}

        if spy_mode:
            location  = random.choice(deck)
            spy_index = random.randint(0, len(recipients) - 1)
            for i, uid in enumerate(recipients):
                assignments[uid] = SPY_CARD if i == spy_index else location
        else:
            shuffled = deck[:]
            random.shuffle(shuffled)
            for i, uid in enumerate(recipients):
                assignments[uid] = shuffled[i % len(shuffled)]

        self.db.set_all_cards(room_id, assignments)

    # ── Clear cards ───────────────────────────────────────────────────────────

    def clear_cards(self, room_id: str):
        room = self.db.get_room(room_id)
        if room:
            self.db.set_all_cards(room_id, {uid: None for uid in room["players"]})

    # ── Player status ─────────────────────────────────────────────────────────

    def set_player_status(self, room_id: str, user_id: str, status: str) -> dict:
        room = self.db.get_room(room_id)
        if not room:
            return {"error": "Room not found"}
        if user_id not in room["players"]:
            return {"error": "Player not found"}
        self.db.update_player(room_id, user_id, {"status": status})
        return {"ok": True}

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _gen_room_id(length: int = 6) -> str:
        return "".join(random.choices(string.ascii_uppercase + string.digits, k=length))
