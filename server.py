from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import Dict
from datetime import datetime
import logging

app = FastAPI()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler("chat.log"), logging.StreamHandler()]
)

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[WebSocket, str] = {}

    async def connect(self, websocket: WebSocket, username: str):
        await websocket.accept()
        self.active_connections[websocket] = username
        await self.broadcast(f"{username} joined the chat")

    def disconnect(self, websocket: WebSocket):
        username = self.active_connections.get(websocket, "Unknown")
        self.active_connections.pop(websocket, None)
        return username

    def format_message(self, username: str, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        return f"{timestamp} {username}: {message}"

    async def broadcast(self, message: str, username: str = None):
        # Если username указан, добавляем временную метку
        if username:
            message = self.format_message(username, message)
        logging.info(message)
        for connection in self.active_connections:
            await connection.send_text(message)


manager = ConnectionManager()


@app.websocket("/ws/{username}")
async def websocket_endpoint(websocket: WebSocket, username: str):
    await manager.connect(websocket, username)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(data, username=username)
    except WebSocketDisconnect:
        username = manager.disconnect(websocket)
        await manager.broadcast(f"{username} left the chat")
