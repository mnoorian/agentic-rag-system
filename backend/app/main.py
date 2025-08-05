from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path

from backend.app.config import settings
from backend.app.api import documents, pipeline, chat, database

# Create FastAPI app
app = FastAPI(
    title="Agentic RAG System",
    description="A sophisticated RAG system with agentic capabilities",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_path = Path(__file__).parent.parent.parent / "frontend" / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), 
              name="static")

# Templates
templates_path = Path(__file__).parent.parent.parent / "frontend" / "templates"
templates = Jinja2Templates(directory=str(templates_path))

# Include API routes
app.include_router(
    documents.router, 
    prefix=f"{settings.api_prefix}/documents", 
    tags=["documents"]
)
app.include_router(
    pipeline.router, 
    prefix=f"{settings.api_prefix}/pipeline", 
    tags=["pipeline"]
)
app.include_router(
    chat.router, 
    prefix=f"{settings.api_prefix}/chat", 
    tags=["chat"]
)
app.include_router(
    database.router, 
    prefix=f"{settings.api_prefix}/database", 
    tags=["database"]
)

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve the main application page"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": "2024-01-01T00:00:00Z",
        "services": {
            "api": "healthy",
            "weaviate": "checking...",
            "ollama": "checking..."
        }
    }


@app.get("/api")
async def api_info():
    """API information endpoint"""
    return {
        "name": "Agentic RAG System API",
        "version": "1.0.0",
        "description": "A sophisticated RAG system with agentic capabilities",
        "endpoints": {
            "docs": "/api/docs",
            "health": "/api/health",
            "documents": "/api/documents",
            "pipeline": "/api/pipeline",
            "chat": "/api/chat"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 