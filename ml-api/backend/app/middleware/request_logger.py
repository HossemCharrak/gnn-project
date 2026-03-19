# Request Logger Middleware
"""
Middleware for logging HTTP requests and responses.
"""
import time
import uuid
from fastapi import Request
from app.core.logging import get_logger

logger = get_logger(__name__)


async def request_logger_middleware(request: Request, call_next):
    """
    Log incoming requests and outgoing responses.
    
    Logs:
    - Request method, path, query params
    - Response status code
    - Request duration
    - Client IP
    """
    # Generate request ID if not exists
    request_id = getattr(request.state, 'request_id', str(uuid.uuid4()))
    request.state.request_id = request_id
    
    # Get client IP
    client_ip = request.client.host if request.client else "unknown"
    
    # Log request
    start_time = time.perf_counter()
    
    logger.info(
        f"Request started: {request.method} {request.url.path}",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "query_params": str(request.query_params),
            "client_ip": client_ip,
            "user_agent": request.headers.get("user-agent", "unknown")
        }
    )
    
    # Process request
    try:
        response = await call_next(request)
        
        # Calculate duration
        duration = (time.perf_counter() - start_time) * 1000  # ms
        
        # Log response
        logger.info(
            f"Request completed: {request.method} {request.url.path}",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round(duration, 2),
                "client_ip": client_ip
            }
        )
        
        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id
        
        return response
        
    except Exception as e:
        duration = (time.perf_counter() - start_time) * 1000
        
        logger.error(
            f"Request failed: {request.method} {request.url.path}",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "duration_ms": round(duration, 2),
                "error": str(e),
                "client_ip": client_ip
            },
            exc_info=True
        )
        
        raise
