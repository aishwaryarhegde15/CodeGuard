from fastapi import APIRouter, WebSocket
from .manager import ConnectionManager

router = APIRouter()
manager = ConnectionManager()

@router.websocket("/ws/{report_id}")
async def websocket_endpoint(websocket: WebSocket, report_id: str):
    await manager.connect(report_id, websocket)
