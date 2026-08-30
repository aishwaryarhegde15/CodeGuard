from typing import Dict
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, ws: WebSocket, job_id: str):
        await ws.accept()
        self.active_connections[job_id] = ws

    def disconnect(self, job_id: str):
        if job_id in self.active_connections:
            del self.active_connections[job_id]

    async def send_personal_message(self, message: str, job_id: str):
        ws = self.active_connections.get(job_id)
        if ws:
            await ws.send_text(message)
            
    async def send_json(self, data: dict, job_id: str):
        ws = self.active_connections.get(job_id)
        if ws:
            await ws.send_json(data)

manager = ConnectionManager()
