# Prediction Router
"""
Prediction endpoints for ML inference.
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends
from typing import Optional

from app.schemas.prediction import (
    PredictionResponse,
    RecommendationRequest,
    RecommendationResponse,
    BatchPredictionRequest,
    BatchPredictionResponse
)
from app.services.prediction import prediction_service
from app.services.validation import validation_service
from app.core.logging import get_logger
from app.core.exceptions import (
    ValidationException,
    InvalidFileException,
    PredictionException,
    ModelNotLoadedException
)

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/predict", tags=["predictions"])


@router.post(
    "/file",
    response_model=PredictionResponse,
    status_code=status.HTTP_200_OK,
    summary="Predict from uploaded file",
    description="Upload a file (image, text, etc.) and get ML model predictions"
)
async def predict_from_file(
    file: UploadFile = File(..., description="File to process"),
):
    """
    Run prediction on uploaded file.
    
    Supports:
    - Images (JPEG, PNG, WebP, BMP)
    - Text files (TXT, CSV, JSON)
    
    Returns:
    - prediction: Model output
    - confidence: Prediction confidence (0-1)
    - inference_time_ms: Processing time
    """
    try:
        # Read file
        content = await file.read()
        
        # Validate
        validation_service.validate_file(
            filename=file.filename,
            content_type=file.content_type,
            file_size=len(content)
        )
        
        # Process
        result = await prediction_service.predict_from_file(
            file_content=content,
            content_type=file.content_type,
            metadata={"filename": file.filename}
        )
        
        logger.info(
            "File prediction completed",
            extra={
                "filename": file.filename,
                "size_bytes": len(content),
                "confidence": result['confidence']
            }
        )
        
        return result
        
    except InvalidFileException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "Invalid file", "message": str(e), "details": e.details}
        )
    except ModelNotLoadedException as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"error": "Model not loaded", "message": str(e)}
        )
    except PredictionException as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Prediction failed", "message": str(e), "details": e.details}
        )
    except Exception as e:
        logger.error(f"Unexpected error in file prediction: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Internal server error", "message": "An unexpected error occurred"}
        )


@router.post(
    "/recommend",
    response_model=RecommendationResponse,
    status_code=status.HTTP_200_OK,
    summary="Get recommendations for user",
    description="Get top-K item recommendations for a specific user (LightGCN model)"
)
async def recommend_for_user(request: RecommendationRequest):
    """
    Get personalized recommendations.
    
    Args:
    - user_id: User ID to get recommendations for
    - top_k: Number of items to recommend (default: 10, max: 100)
    - edge_index: Graph structure (optional)
    
    Returns:
    - recommendations: List of recommended items with scores
    - confidence: Overall confidence
    - inference_time_ms: Processing time
    """
    try:
        # Validate
        validation_service.validate_user_id(request.user_id)
        validation_service.validate_top_k(request.top_k)
        
        # Get recommendations
        result = await prediction_service.recommend_for_user(
            user_id=request.user_id,
            top_k=request.top_k,
            edge_index=request.edge_index
        )
        
        logger.info(
            "Recommendations generated",
            extra={
                "user_id": request.user_id,
                "top_k": request.top_k,
                "count": result['count']
            }
        )
        
        return result
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "Validation error", "message": str(e)}
        )
    except ModelNotLoadedException as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"error": "Model not loaded", "message": str(e)}
        )
    except PredictionException as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Recommendation failed", "message": str(e), "details": e.details}
        )
    except Exception as e:
        logger.error(f"Unexpected error in recommendations: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Internal server error", "message": "An unexpected error occurred"}
        )


@router.post(
    "/recommend/batch",
    response_model=BatchPredictionResponse,
    status_code=status.HTTP_200_OK,
    summary="Batch recommendations",
    description="Get recommendations for multiple users in one request"
)
async def batch_recommend(request: BatchPredictionRequest):
    """
    Get recommendations for multiple users.
    
    Args:
    - user_ids: List of user IDs (max 100)
    - top_k: Number of recommendations per user
    
    Returns:
    - results: List of recommendation results
    - total_count: Number of successful predictions
    - total_inference_time_ms: Total processing time
    """
    try:
        # Validate
        for user_id in request.user_ids:
            validation_service.validate_user_id(user_id)
        validation_service.validate_top_k(request.top_k)
        
        # Process batch
        result = await prediction_service.batch_recommend(
            user_ids=request.user_ids,
            top_k=request.top_k
        )
        
        logger.info(
            "Batch recommendations completed",
            extra={
                "user_count": len(request.user_ids),
                "successful": result['total_count'],
                "top_k": request.top_k
            }
        )
        
        return result
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "Validation error", "message": str(e)}
        )
    except ModelNotLoadedException as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"error": "Model not loaded", "message": str(e)}
        )
    except Exception as e:
        logger.error(f"Unexpected error in batch recommendations: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Internal server error", "message": "An unexpected error occurred"}
        )
