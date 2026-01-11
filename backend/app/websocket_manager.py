from fastapi import WebSocket
from typing import Dict, List
import json
import logging

logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, debate_id: int):
        await websocket.accept()
        if debate_id not in self.active_connections:
            self.active_connections[debate_id] = []
        self.active_connections[debate_id].append(websocket)
        logger.info(f"Client connected to debate {debate_id}. Total connections: {len(self.active_connections[debate_id])}")
    
    def disconnect(self, websocket: WebSocket, debate_id: int):
        if debate_id in self.active_connections:
            if websocket in self.active_connections[debate_id]:
                self.active_connections[debate_id].remove(websocket)
                logger.info(f"Client disconnected from debate {debate_id}. Remaining connections: {len(self.active_connections[debate_id])}")
            
            if not self.active_connections[debate_id]:
                del self.active_connections[debate_id]
    
    async def broadcast(self, debate_id: int, message: dict):
        if debate_id not in self.active_connections:
            return
        
        disconnected = []
        for connection in self.active_connections[debate_id]:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending message to client: {e}")
                disconnected.append(connection)
        
        for connection in disconnected:
            self.disconnect(connection, debate_id)
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")


manager = ConnectionManager()
