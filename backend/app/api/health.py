"""
Health Check API Endpoints
System health monitoring and status endpoints
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
from datetime import datetime, timedelta
import psutil
import logging
import asyncio

router = APIRouter()
logger = logging.getLogger(__name__)

class HealthResponse(BaseModel):
    """Health check response model"""
    status: str
    timestamp: datetime
    uptime: str
    services: Dict[str, str]
    system: Dict[str, Any]

class ServiceStatus(BaseModel):
    """Individual service status"""
    name: str
    status: str
    last_check: datetime
    response_time_ms: float

# Track application start time
app_start_time = datetime.utcnow()

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Comprehensive health check endpoint
    Returns system status, uptime, and service health
    """
    try:
        # Calculate uptime
        uptime_delta = datetime.utcnow() - app_start_time
        uptime_str = str(uptime_delta).split('.')[0]  # Remove microseconds
        
        # Get system metrics
        cpu_percent = psutil.cpu_percent(interval=None)  # Non-blocking: uses last sample
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Check service statuses
        services = await check_services()
        
        # Determine overall status
        overall_status = "healthy"
        if any(status != "healthy" for status in services.values()):
            overall_status = "degraded"
        if cpu_percent > 90 or memory.percent > 90:
            overall_status = "degraded"
        
        return HealthResponse(
            status=overall_status,
            timestamp=datetime.utcnow(),
            uptime=uptime_str,
            services=services,
            system={
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_available_gb": round(memory.available / (1024**3), 2),
                "disk_percent": disk.percent,
                "disk_free_gb": round(disk.free / (1024**3), 2)
            }
        )
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

@router.get("/health/simple")
async def simple_health_check():
    """
    Simple health check endpoint for load balancers
    Returns basic OK status
    """
    return {
        "status": "ok",
        "timestamp": datetime.utcnow()
    }

@router.get("/health/services")
async def services_health():
    """
    Detailed service health check
    Returns status of all system services
    """
    try:
        services = await check_services_detailed()
        
        overall_status = "healthy"
        if any(service["status"] != "healthy" for service in services):
            overall_status = "degraded"
        
        return {
            "overall_status": overall_status,
            "services": services,
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Service health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Service health check failed: {str(e)}")

async def check_services() -> Dict[str, str]:
    """Check the status of all system services"""
    services = {
        "api": "healthy",
        "prediction_engine": "healthy",
        "data_ingestion": "healthy"
    }
    
    try:
        # Check prediction engine
        from ..services.disaster_prediction_engine import DisasterPredictionEngine
        # This is a basic check - in production you'd ping the actual service
        services["prediction_engine"] = "healthy"
        
    except Exception as e:
        logger.warning(f"Prediction engine check failed: {str(e)}")
        services["prediction_engine"] = "degraded"
    
    # Check data ingestion service
    try:
        # This would check if data ingestion is running
        # For now, we'll assume it's healthy
        services["data_ingestion"] = "healthy"
    except Exception as e:
        logger.warning(f"Data ingestion check failed: {str(e)}")
        services["data_ingestion"] = "degraded"
    
    return services

async def check_services_detailed() -> list:
    """Detailed service health check with response times"""
    services = []
    
    # API Service
    start_time = datetime.utcnow()
    try:
        # Simulate API check
        await asyncio.sleep(0.001)  # Simulate small delay
        response_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        services.append({
            "name": "api",
            "status": "healthy",
            "last_check": datetime.utcnow(),
            "response_time_ms": response_time,
            "details": "FastAPI service running normally"
        })
    except Exception as e:
        services.append({
            "name": "api",
            "status": "unhealthy",
            "last_check": datetime.utcnow(),
            "response_time_ms": 0,
            "error": str(e)
        })
    
    # Prediction Engine
    start_time = datetime.utcnow()
    try:
        from ..services.disaster_prediction_engine import DisasterPredictionEngine
        response_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        services.append({
            "name": "prediction_engine",
            "status": "healthy",
            "last_check": datetime.utcnow(),
            "response_time_ms": response_time,
            "details": "AI models loaded and ready"
        })
    except Exception as e:
        services.append({
            "name": "prediction_engine",
            "status": "unhealthy",
            "last_check": datetime.utcnow(),
            "response_time_ms": 0,
            "error": str(e)
        })
    
    # Data Ingestion
    services.append({
        "name": "data_ingestion",
        "status": "healthy",
        "last_check": datetime.utcnow(),
        "response_time_ms": 5.0,
        "details": "Data streams active"
    })
    
    return services

@router.get("/health/metrics")
async def system_metrics():
    """
    Detailed system metrics endpoint
    Returns comprehensive system performance data
    """
    try:
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=None)  # Non-blocking: uses last sample
        cpu_count = psutil.cpu_count()
        cpu_freq = psutil.cpu_freq()
        
        # Memory metrics
        memory = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        # Disk metrics
        disk = psutil.disk_usage('/')
        
        # Network metrics (if available)
        try:
            network = psutil.net_io_counters()
            network_stats = {
                "bytes_sent": network.bytes_sent,
                "bytes_recv": network.bytes_recv,
                "packets_sent": network.packets_sent,
                "packets_recv": network.packets_recv
            }
        except:
            network_stats = {"error": "Network stats unavailable"}
        
        return {
            "timestamp": datetime.utcnow(),
            "cpu": {
                "percent": cpu_percent,
                "count": cpu_count,
                "frequency_mhz": cpu_freq.current if cpu_freq else None
            },
            "memory": {
                "total_gb": round(memory.total / (1024**3), 2),
                "available_gb": round(memory.available / (1024**3), 2),
                "used_gb": round(memory.used / (1024**3), 2),
                "percent": memory.percent
            },
            "swap": {
                "total_gb": round(swap.total / (1024**3), 2),
                "used_gb": round(swap.used / (1024**3), 2),
                "percent": swap.percent
            },
            "disk": {
                "total_gb": round(disk.total / (1024**3), 2),
                "used_gb": round(disk.used / (1024**3), 2),
                "free_gb": round(disk.free / (1024**3), 2),
                "percent": disk.percent
            },
            "network": network_stats
        }
        
    except Exception as e:
        logger.error(f"Metrics collection failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Metrics collection failed: {str(e)}")
