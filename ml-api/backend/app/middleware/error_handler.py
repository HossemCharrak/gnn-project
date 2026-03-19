# Error Handler Middleware
"""
Global error handling middleware.
Catches and formats exceptions consistently.
"""
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import traceback
import uuid

from app.core.logging import get_logger
from app.core.exceptions import APIException

logger = get_logger(__name__)


async def error_handler_middleware(request: Request, call_next):
    """
    Middleware to catch and handle errors globally.
    """
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    try:
        response = await call_next(request)
        return response
        
    except APIException as exc:
        # Our custom exceptions
        logger.error(
            f"API Exception: {exc.message}",
            extra={
                "request_id": request_id,
                "path": request.url.path,
                "details": exc.details
            },
            exc_info=True
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.__class__.__name__,
                "message": exc.message,
                "details": exc.details,
                "request_id": request_id
            }
        )
    
    except StarletteHTTPException as exc:
        # FastAPI HTTP exceptions
        logger.warning(
            f"HTTP Exception: {exc.detail}",
            extra={
                "request_id": request_id,
                "status_code": exc.status_code,
                "path": request.url.path
            }
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "HTTPException",
                "message": str(exc.detail),
                "request_id": request_id
            }
        )
    
    except RequestValidationError as exc:
        # Pydantic validation errors
        logger.warning(
            f"Validation error: {str(exc)}",
            extra={
                "request_id": request_id,
                "path": request.url.path,
                "errors": exc.errors()
            }
        )
        
        errors = [
            {
                "field": ".".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
                "type": error["type"]
            }
            for error in exc.errors()
        ]
        
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": "ValidationError",
                "message": "Invalid request data",
                "details": errors,
                "request_id": request_id
            }
        )
    
    except Exception as exc:
        # Unhandled exceptions
        logger.error(
            f"Unhandled exception: {str(exc)}",
            extra={
                "request_id": request_id,
                "path": request.url.path,
                "traceback": traceback.format_exc()
            },
            exc_info=True
        )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "InternalServerError",
                "message": "An unexpected error occurred",
                "request_id": request_id
            }
        )


def add_error_handlers(app):
    """
    Add custom error handlers to the FastAPI app.
    """
    @app.exception_handler(APIException)
    async def api_exception_handler(request: Request, exc: APIException):
        """Handle custom API exceptions"""
        request_id = getattr(request.state, 'request_id', str(uuid.uuid4()))
        
        logger.error(
            f"API Exception: {exc.message}",
            extra={
                "request_id": request_id,
                "path": request.url.path,
                "details": exc.details
            }
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.__class__.__name__,
                "message": exc.message,
                "details": exc.details,
                "request_id": request_id
            }
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """Handle Pydantic validation errors"""
        request_id = getattr(request.state, 'request_id', str(uuid.uuid4()))
        
        errors = [
            {
                "field": ".".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
                "type": error["type"]
            }
            for error in exc.errors()
        ]
        
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": "ValidationError",
                "message": "Invalid request data",
                "details": errors,
                "request_id": request_id
            }
        )
