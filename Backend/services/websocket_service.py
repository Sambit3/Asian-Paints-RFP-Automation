"""
WebSocket Connection Manager for Real-Time Updates
Handles:
- User-specific WebSocket channels
- Broadcasting system-wide updates
- Clean connection tracking
"""

from fastapi import WebSocket
from typing import Set, Dict


class ConnectionManager:
    def __init__(self):
        # Maps user_id → set of WebSocket connections
        self.active_connections: Dict[int, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: int):
        """Accept WebSocket connection for a specific user"""
        await websocket.accept()

        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()

        self.active_connections[user_id].add(websocket)
        print(f"🔗 WebSocket connected: user={user_id}, total_connections={len(self.active_connections[user_id])}")

    def disconnect(self, websocket: WebSocket, user_id: int):
        """Remove WebSocket connection"""
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)

            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

            print(f"🔌 WebSocket disconnected: user={user_id}")

    async def broadcast_to_user(self, user_id: int, message: dict):
        """Send a message to all WebSockets of a specific user"""
        if user_id in self.active_connections:
            for ws in list(self.active_connections[user_id]):
                try:
                    await ws.send_json(message)
                except Exception as e:
                    print(f"⚠️ Error sending message to user {user_id}: {e}")

    async def broadcast_to_all(self, message: dict):
        """Send a message to every connected WebSocket user"""
        for user_id, connections in self.active_connections.items():
            for ws in list(connections):
                try:
                    await ws.send_json(message)
                except Exception as e:
                    print(f"⚠️ Error broadcasting to user {user_id}: {e}")


# GLOBAL MANAGER INSTANCE
manager = ConnectionManager()
