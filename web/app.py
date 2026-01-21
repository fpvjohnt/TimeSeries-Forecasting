"""FastAPI application for AI Analytics Orchestrator web dashboard."""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from web.api.routes import router

app = FastAPI(
    title="AI Analytics Orchestrator",
    description="Web dashboard for data consistency monitoring",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(router)

# Mount static files
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/")
async def root():
    """Serve the main dashboard page."""
    static_path = Path(__file__).parent / "static" / "index.html"
    if static_path.exists():
        return FileResponse(static_path)
    return {"message": "AI Analytics Orchestrator API", "docs": "/docs"}


@app.get("/run")
async def run_page():
    """Serve the run checks page."""
    static_path = Path(__file__).parent / "static" / "run.html"
    if static_path.exists():
        return FileResponse(static_path)
    return {"message": "Run checks page not found"}


@app.get("/history")
async def history_page():
    """Serve the history page."""
    static_path = Path(__file__).parent / "static" / "history.html"
    if static_path.exists():
        return FileResponse(static_path)
    return {"message": "History page not found"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
