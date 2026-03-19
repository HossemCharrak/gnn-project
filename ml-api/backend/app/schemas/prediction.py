# Prediction Schemas
"""
Pydantic models for prediction requests and responses.
Provides validation and documentation for API endpoints.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, validator


class PredictionRequest(BaseModel):
    """Request model for file-based predictions"""
    
    # Metadata about the request
    user_id: Optional[int] = Field(None, description="User ID for recommendation models")
    top_k: Optional[int] = Field(10, ge=1, le=100, description="Number of recommendations to return")
    
    # Additional parameters
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 123,
                "top_k": 10,
                "metadata": {"session_id": "abc123"}
            }
        }


class RecommendationRequest(BaseModel):
    """Request model specifically for recommendations"""
    
    user_id: int = Field(..., ge=0, description="User ID to get recommendations for")
    top_k: int = Field(10, ge=1, le=100, description="Number of items to recommend")
    edge_index: Optional[List[List[int]]] = Field(None, description="Graph edge index (optional)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 5,
                "top_k": 10
            }
        }


class RecommendationItem(BaseModel):
    """Single recommendation item"""
    
    item_id: int = Field(..., description="Recommended item ID")
    score: float = Field(..., description="Recommendation score")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence level (0-1)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "item_id": 1234,
                "score": 0.856,
                "confidence": 0.923
            }
        }


class PredictionResponse(BaseModel):
    """Response model for predictions"""
    
    prediction: Any = Field(..., description="Model prediction output")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Prediction confidence (0-1)")
    confidence_level: str = Field(..., description="Human-readable confidence level")
    inference_time_ms: float = Field(..., description="Inference time in milliseconds")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "prediction": 5,
                "confidence": 0.94,
                "confidence_level": "very_high",
                "inference_time_ms": 23.45,
                "metadata": {"model_version": "1.0.0"}
            }
        }


class RecommendationResponse(BaseModel):
    """Response model for recommendations"""
    
    user_id: int = Field(..., description="User ID")
    recommendations: List[RecommendationItem] = Field(..., description="List of recommendations")
    count: int = Field(..., description="Number of recommendations")
    recommendation_quality: str = Field(..., description="Overall quality assessment")
    inference_time_ms: float = Field(..., description="Inference time in milliseconds")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 5,
                "recommendations": [
                    {"item_id": 1234, "score": 0.856, "confidence": 0.923},
                    {"item_id": 5678, "score": 0.742, "confidence": 0.875}
                ],
                "count": 2,
                "recommendation_quality": "excellent",
                "inference_time_ms": 15.23
            }
        }


class BatchPredictionRequest(BaseModel):
    """Request model for batch predictions"""
    
    user_ids: List[int] = Field(..., min_items=1, max_items=100, description="List of user IDs")
    top_k: int = Field(10, ge=1, le=100, description="Number of recommendations per user")
    
    @validator('user_ids')
    def validate_user_ids(cls, v):
        if len(v) != len(set(v)):
            raise ValueError('Duplicate user IDs are not allowed')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_ids": [1, 5, 10, 25],
                "top_k": 10
            }
        }


class BatchPredictionResponse(BaseModel):
    """Response model for batch predictions"""
    
    results: List[RecommendationResponse] = Field(..., description="List of prediction results")
    total_count: int = Field(..., description="Total number of predictions")
    total_inference_time_ms: float = Field(..., description="Total inference time in milliseconds")
    
    class Config:
        json_schema_extra = {
            "example": {
                "results": [
                    {
                        "user_id": 1,
                        "recommendations": [],
                        "count": 10,
                        "recommendation_quality": "good",
                        "inference_time_ms": 12.34
                    }
                ],
                "total_count": 1,
                "total_inference_time_ms": 12.34
            }
        }


class ErrorDetail(BaseModel):
    """Error detail model"""
    
    field: Optional[str] = Field(None, description="Field that caused the error")
    message: str = Field(..., description="Error message")
    type: Optional[str] = Field(None, description="Error type")


class ErrorResponse(BaseModel):
    """Standard error response"""
    
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[List[ErrorDetail]] = Field(None, description="Detailed error information")
    request_id: Optional[str] = Field(None, description="Request ID for tracking")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "ValidationError",
                "message": "Invalid input data",
                "details": [
                    {
                        "field": "user_id",
                        "message": "user_id must be a positive integer",
                        "type": "value_error"
                    }
                ],
                "request_id": "req_abc123"
            }
        }
