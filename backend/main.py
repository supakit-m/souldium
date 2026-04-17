"""
main.py — Souldium FastAPI Backend
=====================================
Run:
    pip install -r requirements.txt
    uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json, asyncio, logging

from storage import Storage
from game_logic import GameLogic
from connection_manager import ConnectionManager

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

app = FastAPI(title="Souldium API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # tighten in production
    allow_methods=["*"],
    allow_headers=["*"],
)

db      = Storage()
logic   = GameLogic(db)
manager = ConnectionManager(db)

# ─── HTTP ─────────────────────────────────────────────────────────────────────

class CreateRoomBody(BaseModel):
    host_id:   str
    host_name: str
    deck:      list[str]
    options:   dict
    game_type: str = "custom"

class JoinRoomBody(BaseModel):
    user_id:   str
    user_name: str


@app.post("/rooms")
async def create_room(body: CreateRoomBody):
    room_id = logic.create_room(
        host_id=body.host_id,
        host_name=body.host_name,
        deck=body.deck,
        options=body.options,
        game_type=body.game_type,
    )
    log.info(f"Room created: {room_id} by {body.host_name}")
    return {"roomId": room_id}


@app.post("/rooms/{room_id}/join")
async def join_room(room_id: str, body: JoinRoomBody):
    room = db.get_room(room_id)
    if not room:
        raise HTTPException(404, "Room not found")
    result = logic.join_room(room_id, body.user_id, body.user_name)
    if "error" in result:
        raise HTTPException(400, result["error"])
    return result


@app.get("/rooms/{room_id}")
async def get_room(room_id: str):
    room = db.get_room(room_id)
    if not room:
        raise HTTPException(404, "Room not found")
    return {"exists": True, "status": room["status"], "playerCount": len(room["players"])}


# ─── WebSocket ────────────────────────────────────────────────────────────────

@app.websocket("/ws/{room_id}/{user_id}")
async def websocket_endpoint(ws: WebSocket, room_id: str, user_id: str):
    room = db.get_room(room_id)
    if not room:
        await ws.close(code=4004, reason="Room not found")
        return
    if user_id not in room["players"]:
        await ws.close(code=4003, reason="Player not in room")
        return

    await manager.connect(ws, room_id, user_id)
    db.set_online(room_id, user_id, True)
    await manager.send_state(ws, room_id, user_id)
    await manager.broadcast_state(room_id)

    try:
        while True:
            raw = await ws.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                await manager.send_error(ws, "Invalid JSON")
                continue
            await handle_message(ws, room_id, user_id, msg)

    except WebSocketDisconnect:
        manager.disconnect(room_id, user_id)
        db.set_online(room_id, user_id, False)
        await manager.broadcast_state(room_id)


async def handle_message(ws: WebSocket, room_id: str, user_id: str, msg: dict):
    t    = msg.get("type")
    room = db.get_room(room_id)
    if not room:
        return

    player  = room["players"].get(user_id)
    is_host = player and player.get("role") == "HOST"

    # identify — name update on reconnect
    if t == "identify":
        name = msg.get("name", "").strip()
        if name:
            db.update_player(room_id, user_id, {"name": name})
        await manager.broadcast_state(room_id)

    # start_game
    elif t == "start_game":
        if not is_host:
            return await manager.send_error(ws, "Only host can start the game")
        result = logic.start_game(room_id)
        if "error" in result:
            return await manager.send_error(ws, result["error"])
        await manager.broadcast_state(room_id)

    # deal_cards / redeal
    elif t in ("deal_cards", "redeal"):
        if not is_host:
            return await manager.send_error(ws, "Only host can deal cards")
        logic.deal_cards(room_id)
        await manager.broadcast_state(room_id)

    # eliminate
    elif t == "eliminate":
        if not is_host:
            return await manager.send_error(ws, "Only host can eliminate players")
        result = logic.set_player_status(room_id, msg.get("targetId"), "OUT")
        if "error" in result:
            return await manager.send_error(ws, result["error"])
        await manager.broadcast_state(room_id)

    # revive
    elif t == "revive":
        if not is_host:
            return await manager.send_error(ws, "Only host can revive players")
        logic.set_player_status(room_id, msg.get("targetId"), "ALIVE")
        await manager.broadcast_state(room_id)

    # change_role
    elif t == "change_role":
        if not is_host:
            return await manager.send_error(ws, "Only host can change roles")
        new_role = msg.get("role")
        if new_role not in ("PLAYER", "SPECTATOR"):
            return await manager.send_error(ws, "Invalid role")
        db.update_player(room_id, msg.get("targetId"), {"role": new_role})
        await manager.broadcast_state(room_id)

    # kick
    elif t == "kick":
        if not is_host:
            return await manager.send_error(ws, "Only host can kick players")
        target_id = msg.get("targetId")
        if target_id == user_id:
            return await manager.send_error(ws, "Cannot kick yourself")
        target_ws = manager.get_ws(room_id, target_id)
        if target_ws:
            await target_ws.send_text(json.dumps({"type": "kicked"}))
            manager.disconnect(room_id, target_id)
        db.remove_player(room_id, target_id)
        await manager.broadcast_state(room_id)

    # end_game
    elif t == "end_game":
        if not is_host:
            return await manager.send_error(ws, "Only host can end the game")
        db.update_room(room_id, {"status": "LOBBY"})
        logic.clear_cards(room_id)
        await manager.broadcast_state(room_id)

    # reveal_card — whoami mode: player peeked at their own card
    elif t == "reveal_card":
        db.update_player(room_id, user_id, {"card_revealed": True})
        await manager.broadcast_state(room_id)

    # leave
    elif t == "leave":
        manager.disconnect(room_id, user_id)
        db.remove_player(room_id, user_id)
        if is_host:
            fresh = db.get_room(room_id)
            remaining = list(fresh["players"].keys()) if fresh else []
            if remaining:
                db.update_player(room_id, remaining[0], {"role": "HOST"})
                await manager.broadcast_state(room_id)
            else:
                db.delete_room(room_id)
        else:
            await manager.broadcast_state(room_id)
        await ws.close()

    else:
        log.warning(f"[{room_id}] Unknown message type: {t}")


# ─── Startup ──────────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup():
    db.load()
    asyncio.create_task(periodic_cleanup())


async def periodic_cleanup():
    while True:
        await asyncio.sleep(600)
        cleaned = db.cleanup_stale_rooms(max_idle_seconds=7200)
        if cleaned:
            log.info(f"Cleaned up {cleaned} stale room(s)")
