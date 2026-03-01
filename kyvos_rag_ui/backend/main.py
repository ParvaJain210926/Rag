"""
Main FastAPI application for Kyvos RAG UI
"""

import os
import asyncio
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn

from .api import documents, chat, tree, analytics
from .services.rag_service import RAGService
from .services.document_service import DocumentService
from .models.config import Settings

# Global services
rag_service = None
document_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global rag_service, document_service
    
    # Initialize services
    settings = Settings()
    rag_service = RAGService(settings)
    document_service = DocumentService(settings)
    
    # Store services in app state
    app.state.rag_service = rag_service
    app.state.document_service = document_service
    
    print("🚀 Kyvos RAG UI started successfully!")
    print(f"📁 Document storage: {settings.document_storage_path}")
    print(f"🌐 API available at: http://{settings.host}:{settings.port}")
    
    yield
    
    # Cleanup
    print("🔄 Shutting down Kyvos RAG UI...")

def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    app = FastAPI(
        title="Kyvos RAG UI",
        description="Plug & Play Web Interface for Kyvos RAG System",
        version="1.0.0",
        lifespan=lifespan
    )
    
    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include API routers
    app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
    app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
    app.include_router(tree.router, prefix="/api/tree", tags=["tree"])
    app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])
    
    # Static files
    static_dir = Path(__file__).parent / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    
    # Frontend serving
    frontend_dir = Path(__file__).parent.parent / "frontend" / "build"
    if frontend_dir.exists():
        @app.get("/", include_in_schema=False)
        async def serve_frontend():
            return FileResponse(str(frontend_dir / "index.html"))
        
        @app.get("/{path:path}", include_in_schema=False)
        async def serve_frontend_files(path: str):
            file_path = frontend_dir / path
            if file_path.exists() and file_path.is_file():
                return FileResponse(str(file_path))
            return FileResponse(str(frontend_dir / "index.html"))
    
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "service": "kyvos-rag-ui"}
    
    @app.get("/api/info")
    async def get_info():
        return {
            "name": "Kyvos RAG UI",
            "version": "1.0.0",
            "features": [
                "document_upload",
                "tree_indexing", 
                "reasoning_retrieval",
                "real_time_chat",
                "analytics"
            ]
        }
    
    return app

# Create app instance
app = create_app()

if __name__ == "__main__":
    settings = Settings()
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )
