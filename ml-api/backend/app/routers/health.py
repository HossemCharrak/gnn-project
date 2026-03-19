# Health Check Router
"""
Health check and readiness probe endpoints.
"""
import time
from datetime import datetime
from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.schemas.health import (
    HealthStatus,
    DetailedHealthResponse,
    ModelHealthStatus,
    SystemHealthStatus,
    ReadinessResponse
)
from app.ml.loader import model_manager
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["health"])

# Track server start time
START_TIME = time.time()


@router.get(
    "/health",
    response_model=HealthStatus,
    status_code=status.HTTP_200_OK,
    summary="Basic health check",
    description="Returns basic health status of the service"
)
async def health_check():
    """
    Basic health check endpoint.
    
    Returns:
        - status: Service health status
        - timestamp: Current server time
        - version: API version
        - uptime_seconds: Time since server started
    """
    uptime = time.time() - START_TIME
    
    return HealthStatus(
        status="healthy",
        timestamp=datetime.utcnow(),
        version=settings.APP_VERSION,
        uptime_seconds=round(uptime, 2)
    )


@router.get(
    "/health/detailed",
    response_model=DetailedHealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Detailed health check",
    description="Returns detailed health status including model and system info"
)
async def detailed_health_check():
    """
    Detailed health check with model and system information.
    
    Checks:
    - Model loading status
    - System resources (CPU, memory)
    - Device availability
    """
    uptime = time.time() - START_TIME
    
    # Model status
    model_loaded = model_manager.is_ready()
    model_status = ModelHealthStatus(
        loaded=model_loaded,
        device=str(model_manager.get_device()),
        model_path=str(settings.MODEL_PATH) if model_loaded else None,
        load_time_seconds=None  # Could track this in model_manager
    )
    
    # System status (optional - requires psutil)
    system_status = None
    try:
        import psutil
        system_status = SystemHealthStatus(
            cpu_percent=psutil.cpu_percent(interval=0.1),
            memory_percent=psutil.virtual_memory().percent,
            disk_percent=psutil.disk_usage('/').percent
        )
    except ImportError:
        logger.debug("psutil not available, skipping system metrics")
    except Exception as e:
        logger.warning(f"Failed to get system metrics: {str(e)}")
    
    # Determine overall status
    overall_status = "healthy"
    if not model_loaded:
        overall_status = "degraded"
    
    if system_status:
        if system_status.cpu_percent > 90 or system_status.memory_percent > 90:
            overall_status = "degraded"
    
    return DetailedHealthResponse(
        status=overall_status,
        timestamp=datetime.utcnow(),
        version=settings.APP_VERSION,
        uptime_seconds=round(uptime, 2),
        model=model_status,
        system=system_status
    )


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    status_code=status.HTTP_200_OK,
    summary="Readiness probe",
    description="Kubernetes-style readiness probe"
)
async def readiness_check():
    """
    Readiness probe for container orchestration.
    
    Returns:
    - ready: Boolean indicating if service can accept traffic
    - model_loaded: Whether ML model is loaded
    - checks: Individual component checks
    """
    model_loaded = model_manager.is_ready()
    
    checks = {
        "model": model_loaded,
        # Add other checks as needed (database, cache, etc.)
    }
    
    ready = all(checks.values())
    
    return ReadinessResponse(
        ready=ready,
        model_loaded=model_loaded,
        checks=checks
    )


@router.get(
    "/liveness",
    status_code=status.HTTP_200_OK,
    summary="Liveness probe",
    description="Kubernetes-style liveness probe"
)
async def liveness_check():
    """
    Liveness probe for container orchestration.
    
    Simple check that the server is running and responsive.
    """
    return JSONResponse(
        content={"status": "alive"},
        status_code=status.HTTP_200_OK
    )
