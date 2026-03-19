# Health Check Schemas
"""
Pydantic models for health check endpoints.
"""
from typing import Dict, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class HealthStatus(BaseModel):
    """Health status response"""
    
    status: str = Field(..., description="Service status (healthy, degraded, unhealthy)")
    timestamp: datetime = Field(..., description="Current server timestamp")
    version: str = Field(..., description="API version")
    uptime_seconds: float = Field(..., description="Server uptime in seconds")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": "2024-01-15T10:30:00Z",
                "version": "1.0.0",
                "uptime_seconds": 3600.5
            }
        }


class ModelHealthStatus(BaseModel):
    """Model health status"""
    
    loaded: bool = Field(..., description="Whether model is loaded")
    device: str = Field(..., description="Device model is running on (cpu/cuda)")
    model_path: Optional[str] = Field(None, description="Path to model file")
    load_time_seconds: Optional[float] = Field(None, description="Time taken to load model")
    
    class Config:
        json_schema_extra = {
            "example": {
                "loaded": True,
                "device": "cuda:0",
                "model_path": "/models/lightgcn_model.pth",
                "load_time_seconds": 2.3
            }
        }


class SystemHealthStatus(BaseModel):
    """System resource health status"""
    
    cpu_percent: float = Field(..., ge=0.0, le=100.0, description="CPU usage percentage")
    memory_percent: float = Field(..., ge=0.0, le=100.0, description="Memory usage percentage")
    disk_percent: Optional[float] = Field(None, ge=0.0, le=100.0, description="Disk usage percentage")
    
    class Config:
        json_schema_extra = {
            "example": {
                "cpu_percent": 45.2,
                "memory_percent": 62.8,
                "disk_percent": 70.1
            }
        }


class DetailedHealthResponse(BaseModel):
    """Detailed health check response"""
    
    status: str = Field(..., description="Overall service status")
    timestamp: datetime = Field(..., description="Current server timestamp")
    version: str = Field(..., description="API version")
    uptime_seconds: float = Field(..., description="Server uptime in seconds")
    model: ModelHealthStatus = Field(..., description="Model status")
    system: Optional[SystemHealthStatus] = Field(None, description="System resource status")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": "2024-01-15T10:30:00Z",
                "version": "1.0.0",
                "uptime_seconds": 3600.5,
                "model": {
                    "loaded": True,
                    "device": "cuda:0",
                    "model_path": "/models/lightgcn_model.pth",
                    "load_time_seconds": 2.3
                },
                "system": {
                    "cpu_percent": 45.2,
                    "memory_percent": 62.8,
                    "disk_percent": 70.1
                }
            }
        }


class ReadinessResponse(BaseModel):
    """Readiness probe response"""
    
    ready: bool = Field(..., description="Whether service is ready to accept requests")
    model_loaded: bool = Field(..., description="Whether model is loaded")
    checks: Dict[str, bool] = Field(..., description="Individual readiness checks")
    
    class Config:
        json_schema_extra = {
            "example": {
                "ready": True,
                "model_loaded": True,
                "checks": {
                    "model": True,
                    "database": True,
                    "cache": True
                }
            }
        }
