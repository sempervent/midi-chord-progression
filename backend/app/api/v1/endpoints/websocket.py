from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from uuid import UUID
from typing import Dict, Set
from app.db.database import get_db
from app.db.models import User, Project
import json

router = APIRouter()

# Store active connections per project
active_connections: Dict[UUID, Set[WebSocket]] = {}


async def verify_project_access(project_id: UUID, user_id: UUID, db: Session) -> bool:
    """Verify user has access to project."""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.owner_id == user_id
    ).first()
    return project is not None


@router.websocket("/projects/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: UUID):
    await websocket.accept()

    # TODO: Add authentication to WebSocket
    # For now, allow connection (in production, verify JWT token)

    if project_id not in active_connections:
        active_connections[project_id] = set()
    active_connections[project_id].add(websocket)

    try:
        while True:
            data = await websocket.receive_text()
            # Echo or broadcast to other clients
            message = json.loads(data)
            if message.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
            elif message.get("type") == "broadcast":
                # Broadcast to all connections for this project
                for connection in active_connections[project_id]:
                    if connection != websocket:
                        await connection.send_text(data)
    except WebSocketDisconnect:
        active_connections[project_id].discard(websocket)
        if not active_connections[project_id]:
            del active_connections[project_id]


async def broadcast_project_update(project_id: UUID, message: dict):
    """Broadcast update to all connected clients."""
    if project_id in active_connections:
        message_str = json.dumps(message)
        disconnected = set()
        for connection in active_connections[project_id]:
            try:
                await connection.send_text(message_str)
            except Exception:
                disconnected.add(connection)
        # Clean up disconnected clients
        active_connections[project_id] -= disconnected

