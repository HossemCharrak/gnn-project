# Prediction Service
"""
Business logic for predictions.
Orchestrates preprocessing, inference, and postprocessing.
"""
from typing import Dict, Any, List
import time

from app.ml.preprocessor import Preprocessor
from app.ml.inference import InferenceEngine
from app.ml.postprocessor import Postprocessor
from app.core.logging import get_logger
from app.core.exceptions import PredictionException

logger = get_logger(__name__)


class PredictionService:
    """
    Orchestrates the complete prediction pipeline.
    """
    
    def __init__(self):
        self.preprocessor = Preprocessor()
        self.inference_engine = InferenceEngine()
        self.postprocessor = Postprocessor()
        self.logger = logger
    
    async def predict_from_file(
        self,
        file_content: bytes,
        content_type: str,
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Complete prediction pipeline from uploaded file.
        
        Args:
            file_content: Raw file bytes
            content_type: MIME type
            metadata: Additional metadata
        
        Returns:
            Formatted prediction result
        """
        start_time = time.perf_counter()
        
        try:
            # Step 1: Preprocess
            self.logger.info("Starting preprocessing")
            preprocessed = self.preprocessor.preprocess_file(file_content, content_type)
            
            # Step 2: Validate
            if hasattr(preprocessed, 'dtype'):  # torch.Tensor
                self.preprocessor.validate_tensor(preprocessed)
            
            # Step 3: Inference
            self.logger.info("Running inference")
            raw_result = self.inference_engine.predict(preprocessed)
            
            # Step 4: Postprocess
            self.logger.info("Postprocessing result")
            formatted_result = self.postprocessor.format_prediction(
                prediction=raw_result['prediction'],
                confidence=raw_result['confidence'],
                metadata=metadata
            )
            
            # Add inference time
            formatted_result['inference_time_ms'] = raw_result.get('inference_time_ms', 0)
            
            total_time = (time.perf_counter() - start_time) * 1000
            self.logger.info(
                "Prediction completed",
                extra={
                    "total_time_ms": total_time,
                    "inference_time_ms": formatted_result['inference_time_ms']
                }
            )
            
            return formatted_result
            
        except Exception as e:
            self.logger.error(f"Prediction pipeline failed: {str(e)}", exc_info=True)
            raise PredictionException(
                message="Prediction pipeline failed",
                details={"error": str(e)}
            )
    
    async def recommend_for_user(
        self,
        user_id: int,
        top_k: int = 10,
        edge_index: List[List[int]] = None
    ) -> Dict[str, Any]:
        """
        Get recommendations for a specific user.
        
        Args:
            user_id: User ID
            top_k: Number of recommendations
            edge_index: Graph structure (optional)
        
        Returns:
            Formatted recommendation result
        """
        start_time = time.perf_counter()
        
        try:
            # Prepare input
            input_data = {
                'user_id': user_id,
                'top_k': top_k,
                'edge_index': edge_index
            }
            
            # Run inference
            self.logger.info(f"Generating recommendations for user {user_id}")
            raw_result = self.inference_engine.predict(input_data)
            
            # Format recommendations
            formatted_result = self.postprocessor.format_recommendations(
                recommendations=raw_result['prediction'],
                user_id=user_id
            )
            
            # Add inference time
            formatted_result['inference_time_ms'] = raw_result.get('inference_time_ms', 0)
            
            total_time = (time.perf_counter() - start_time) * 1000
            self.logger.info(
                "Recommendations generated",
                extra={
                    "user_id": user_id,
                    "count": len(raw_result['prediction']),
                    "time_ms": total_time
                }
            )
            
            return formatted_result
            
        except Exception as e:
            self.logger.error(
                f"Recommendation generation failed for user {user_id}: {str(e)}",
                exc_info=True
            )
            raise PredictionException(
                message=f"Failed to generate recommendations for user {user_id}",
                details={"error": str(e), "user_id": user_id}
            )
    
    async def batch_recommend(
        self,
        user_ids: List[int],
        top_k: int = 10,
        edge_index: List[List[int]] = None
    ) -> Dict[str, Any]:
        """
        Get recommendations for multiple users.
        
        Args:
            user_ids: List of user IDs
            top_k: Number of recommendations per user
            edge_index: Graph structure (optional)
        
        Returns:
            Dictionary with results for all users
        """
        start_time = time.perf_counter()
        
        results = []
        
        for user_id in user_ids:
            try:
                result = await self.recommend_for_user(user_id, top_k, edge_index)
                results.append(result)
            except Exception as e:
                self.logger.warning(f"Failed to get recommendations for user {user_id}: {str(e)}")
                # Continue with other users
                continue
        
        total_time = (time.perf_counter() - start_time) * 1000
        
        return {
            'results': results,
            'total_count': len(results),
            'total_inference_time_ms': round(total_time, 2)
        }


# Singleton instance
prediction_service = PredictionService()
