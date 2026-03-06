from fastapi import WebSocket
from typing import Dict, List

class ConnectionManager:

    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, report_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.setdefault(report_id, []).append(websocket)

    async def send_update(self, report_id: str, message: dict):
        if report_id in self.active_connections:
            for connection in self.active_connections[report_id]:
                await connection.send_json(message)
