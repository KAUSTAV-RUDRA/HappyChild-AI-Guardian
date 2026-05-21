from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import logging

logger = logging.getLogger("HappyChild-AI")
router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"New WebSocket connection. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Error sending message to websocket: {e}")

manager = ConnectionManager()

@router.websocket('/')
async def alerts_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        await websocket.send_text('Connected to HappyChild Alerts!')
        while True:
            data = await websocket.receive_text()
            # If the user sends a message, echo it back and broadcast to other clients
            await manager.broadcast(f"Alert: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket connection error: {e}")
        manager.disconnect(websocket)
