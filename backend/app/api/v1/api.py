from fastapi import APIRouter
from app.api.v1.endpoints import auth, projects, suggestions, exports, websocket, meta

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(suggestions.router, prefix="/projects", tags=["suggestions"])
api_router.include_router(exports.router, prefix="/projects", tags=["exports"])
api_router.include_router(websocket.router, prefix="/ws", tags=["websocket"])
api_router.include_router(meta.router, prefix="/meta", tags=["meta"])

