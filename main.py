"""
Anaadya Studio — Backend API
FastAPI application entry point
"""
import os
os.environ["U2NET_HOME"] = "/tmp/rembg_models"

# Pre-load rembg model at startup to avoid timeout on first request
try:
    from rembg import remove
    from PIL import Image
    from io import BytesIO
    _test = Image.new("RGB", (10, 10), (255, 255, 255))
    _buf = BytesIO()
    _test.save(_buf, format="PNG")
    remove(_buf.getvalue())
    print("[Startup] rembg model pre-loaded successfully")
except Exception as e:
    print(f"[Startup] rembg preload skipped: {e}")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config.settings import settings

# Import all routers
from routes.validate import router as validate_router
from routes.prompt import router as prompt_router
from routes.generate import router as generate_router
from routes.review import router as review_router
from routes.download import router as download_router
from routes.rotation import router as rotation_router
from routes.log import router as log_router
from routes.job import router as job_router

app = FastAPI(
    title="Anaadya Studio API",
    description="AI-powered jewellery image generation for Anaadya Collectionz..",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — only allow Anaadya Studio frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:5173",
        "http://localhost:3000",
        "https://anaadya-studio-frontend.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Register all routers under /api prefix
app.include_router(validate_router, prefix="/api", tags=["Validation"])
app.include_router(prompt_router, prefix="/api", tags=["Prompt"])
app.include_router(generate_router, prefix="/api", tags=["Generation"])
app.include_router(review_router, prefix="/api", tags=["Review"])
app.include_router(download_router, prefix="/api", tags=["Download"])
app.include_router(rotation_router, prefix="/api", tags=["Rotation"])
app.include_router(log_router, prefix="/api", tags=["Log"])
app.include_router(job_router, prefix="/api", tags=["Job"])


@app.get("/")
async def root():
    return {
        "name": "Anaadya Studio API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }
