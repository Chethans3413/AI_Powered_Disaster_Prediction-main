"""
AI-Powered Disaster Prediction System - Main FastAPI Application
Enhanced with comprehensive error handling, logging, and production-ready features
"""

import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import uvicorn
import os
import logging
from datetime import datetime
from dotenv import load_dotenv

"""Make sure project root is on sys.path when running as `python backend/main.py`.
This allows absolute imports like `backend.app.*` to work reliably.
"""
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ── GPU SETUP (must happen before TF/PyTorch framework imports) ──────────────
from backend.app.utils.gpu_setup import configure_gpu, GPU_INFO  # noqa: E402
configure_gpu()  # Pins RTX over Intel iGPU for both TensorFlow & PyTorch
# ─────────────────────────────────────────────────────────────────────────────

from backend.app.api import (
    predictions,
    emergency,
    health,
    safety,
    navigation,
    offline,
    location,
    weather,
    data_management,
    notifications,
    user_contacts,
    broadcast_alerts,
    auth,
    ai_training,
    admin_resources,
    model_predictions,
    agents,                            # 🤖 NEW
)
from backend.app.agents.orchestrator import agent_orchestrator  # 🤖 NEW
from backend.app.services.disaster_prediction_engine import DisasterPredictionEngine
from backend.app.database.database import init_database

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/app.log', mode='a') if os.path.exists('logs') else logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Disaster Prediction System",
    description="Real-time disaster prediction and emergency response platform",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Add GZip compression middleware (reduces response size by ~70%)
app.add_middleware(GZipMiddleware, minimum_size=1000, compresslevel=6)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    max_age=3600,  # Cache preflight requests for 1 hour
)

# Add trusted host middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*.disaster-prediction.com"]
)

# Initialize prediction engine (lazy loading)
prediction_engine = None

# Global exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.error(f"HTTP error occurred: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "timestamp": datetime.utcnow().isoformat()}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors(), "timestamp": datetime.utcnow().isoformat()}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unexpected error: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An unexpected error occurred. Please contact support.",
            "timestamp": datetime.utcnow().isoformat()
        }
    )

# Request logging middleware with caching headers
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = datetime.utcnow()
    response = await call_next(request)
    process_time = (datetime.utcnow() - start_time).total_seconds()
    
    # Add performance headers
    response.headers["X-Process-Time"] = f"{process_time:.3f}"
    
    # Add caching headers for static endpoints
    if request.url.path.startswith("/api/v1/health"):
        response.headers["Cache-Control"] = "public, max-age=30"  # Cache health checks for 30s
    elif request.method == "GET":
        response.headers["Cache-Control"] = "public, max-age=60"  # Cache GET requests for 1 min
    
    logger.info(f"{request.method} {request.url.path} - Status: {response.status_code} - Time: {process_time:.3f}s")
    return response

# Include routers
app.include_router(predictions.router, prefix="/api/v1", tags=["predictions"])
app.include_router(emergency.router, prefix="/api/v1", tags=["emergency"])
app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(safety.router, prefix="/api/v1", tags=["safety"])
app.include_router(navigation.router, prefix="/api/v1", tags=["navigation"])
app.include_router(offline.router, prefix="/api/v1", tags=["offline"])
app.include_router(location.router, prefix="/api/v1", tags=["location"])
app.include_router(weather.router, prefix="/api/v1", tags=["weather"])
app.include_router(auth.router, prefix="/api/v1", tags=["authentication"])
app.include_router(data_management.router, prefix="/api/v1", tags=["data-management"])
app.include_router(notifications.router, prefix="/api/v1", tags=["notifications"])
app.include_router(user_contacts.router, prefix="/api/v1", tags=["users"])
app.include_router(broadcast_alerts.router, prefix="/api/v1", tags=["alerts"])
app.include_router(ai_training.router, prefix="/api/v1", tags=["ai-training"])
app.include_router(admin_resources.router, tags=["admin-resources"])
app.include_router(model_predictions.router, prefix="/api/v1", tags=["model-predictions"])
app.include_router(agents.router, prefix="/api/v1", tags=["agents"])   # 🤖 AI Agents

# Import and include Emergency Mesh router
from backend.app.api import emergency_mesh
app.include_router(emergency_mesh.router, prefix="/api/v1", tags=["emergency-mesh"])

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("="*60)
    logger.info("🚀 Starting AI-Powered Disaster Prediction System...")
    logger.info(f"Environment: {os.getenv('ENVIRONMENT', 'development')}")
    logger.info(f"Host: {os.getenv('FASTAPI_HOST', '0.0.0.0')}")
    logger.info(f"Port: {os.getenv('FASTAPI_PORT', '8000')}")

    # Report active GPU
    if GPU_INFO.get("gpu_configured"):
        logger.info(f"🎮 GPU Device  : {GPU_INFO.get('gpu_name', 'Unknown')}")
        logger.info(f"💾 VRAM        : {GPU_INFO.get('vram_gb', '?')} GB")
        logger.info(f"⚡ Frameworks  : TF={GPU_INFO.get('tensorflow_on_gpu')} | PT={GPU_INFO.get('pytorch_on_gpu')}")
    else:
        logger.warning("⚠️  No GPU configured — running on CPU")

    # Initialize database
    try:
        await init_database()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
    
    logger.info("✅ Server ready - models will load on first request")
    logger.info("📚 API Documentation: http://localhost:8000/api/docs")
    logger.info("="*60)

    # Start AI Agents — must be AFTER DB init
    try:
        await agent_orchestrator.start()
        logger.info("🤖 AI Agents started (5 agents: DataFetch, Prediction, Alert, ModelHealth, ResponseCoord)")
    except Exception as e:
        logger.error(f"❌ Agent Orchestrator failed to start: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("🛑 Shutting down Disaster Prediction System...")
    await agent_orchestrator.stop()
    logger.info("✅ Cleanup completed successfully")

@app.get("/")
async def root():
    """Root endpoint with system information"""
    return {
        "message": "AI-Powered Disaster Prediction System",
        "version": "1.0.0",
        "status": "operational",
        "capabilities": [
            "Hurricane prediction",
            "Earthquake detection", 
            "Flood forecasting",
            "Forest fire detection",
            "Emergency routing",
            "Real-time alerts",
            "Safety protocols and incident management",
            "Location-based emergency services",
            "Safe route navigation with traffic analysis",
            "Offline communication via Bluetooth/Wi-Fi",
            "Real-time location prediction",
            "Privacy-protected location tracking"
        ],
        "docs": "/api/docs"
    }

if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host=os.getenv("FASTAPI_HOST", "0.0.0.0"),
        port=int(os.getenv("FASTAPI_PORT", 8000)),
        reload=os.getenv("DEBUG", "False").lower() == "true"
    )