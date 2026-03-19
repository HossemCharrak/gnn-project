# Inference Engine
"""
Model inference logic.
Handles prediction with proper error handling and performance tracking.
"""
import time
from typing import Any, Dict, Union
import torch
import numpy as np

from app.ml.loader import model_manager
from app.ml.preprocessor import Preprocessor
from app.core.logging import get_logger
from app.core.exceptions import InferenceException, ModelNotLoadedException

logger = get_logger(__name__)


class InferenceEngine:
    """
    Handles model inference.
    Stateless - safe to instantiate per request.
    """
    
    def __init__(self):
        self.preprocessor = Preprocessor()
        self.logger = logger
    
    @torch.no_grad()
    def predict(
        self,
        input_data: Union[torch.Tensor, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Run model inference.
        
        Args:
            input_data: Preprocessed input (tensor or dict)
        
        Returns:
            Dictionary containing:
                - prediction: Model output
                - confidence: Prediction confidence (0-1)
                - inference_time_ms: Time taken for inference
        
        Raises:
            InferenceException: If inference fails
            ModelNotLoadedException: If model not loaded
        """
        if not model_manager.is_ready():
            raise ModelNotLoadedException()
        
        start_time = time.perf_counter()
        
        try:
            model = model_manager.get_model()
            device = model_manager.get_device()
            
            # Handle different input types
            if isinstance(input_data, torch.Tensor):
                result = self._predict_tensor(model, input_data, device)
            elif isinstance(input_data, dict):
                result = self._predict_recommendation(model, input_data, device)
            else:
                raise ValueError(f"Unsupported input type: {type(input_data)}")
            
            inference_time = (time.perf_counter() - start_time) * 1000  # ms
            
            result['inference_time_ms'] = round(inference_time, 2)
            
            self.logger.info(
                "Inference completed",
                extra={"duration_ms": inference_time}
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Inference failed: {str(e)}", exc_info=True)
            raise InferenceException(
                message="Model inference failed",
                details={"error": str(e)}
            )
    
    def _predict_tensor(
        self,
        model: torch.nn.Module,
        input_tensor: torch.Tensor,
        device: torch.device
    ) -> Dict[str, Any]:
        """
        Run inference on tensor input (e.g., images).
        """
        # Move to device
        input_tensor = input_tensor.to(device)
        
        # Forward pass
        output = model(input_tensor)
        
        # Convert output to CPU numpy
        if isinstance(output, tuple):
            output = output[0]
        
        output = output.cpu().numpy()
        
        # Get prediction and confidence
        if output.ndim > 1:
            # Classification case
            probabilities = self._softmax(output[0])
            predicted_class = int(np.argmax(probabilities))
            confidence = float(probabilities[predicted_class])
            
            return {
                'prediction': predicted_class,
                'confidence': confidence,
                'probabilities': probabilities.tolist()
            }
        else:
            # Regression case
            prediction = float(output[0])
            return {
                'prediction': prediction,
                'confidence': 1.0  # Regression doesn't have confidence
            }
    
    def _predict_recommendation(
        self,
        model: torch.nn.Module,
        input_data: Dict[str, Any],
        device: torch.device
    ) -> Dict[str, Any]:
        """
        Run inference for recommendation model (LightGCN).
        
        Returns top-K recommended items for a user.
        """
        user_id = input_data['user_id']
        top_k = input_data.get('top_k', 10)
        
        # For LightGCN, we can use learned embeddings directly
        # without graph propagation for inference
        # This is faster and works well for production serving
        
        # Use the learned embeddings directly (0-layer, no propagation)
        user_emb = model.user_embedding.weight
        item_emb = model.item_embedding.weight
        
        # Get user embedding
        user_embedding = user_emb[user_id:user_id+1]
        
        # Compute scores for all items
        scores = (user_embedding @ item_emb.T).squeeze(0)
        scores = scores.cpu().numpy()
        
        # Get top-K items
        top_k_indices = np.argsort(scores)[-top_k:][::-1]
        top_k_scores = scores[top_k_indices]
        
        # Normalize scores to confidence (0-1)
        scores_normalized = self._sigmoid(top_k_scores)
        
        recommendations = [
            {
                'item_id': int(item_id),
                'score': float(score),
                'confidence': float(conf)
            }
            for item_id, score, conf in zip(top_k_indices, top_k_scores, scores_normalized)
        ]
        
        return {
            'prediction': recommendations,
            'confidence': float(np.mean(scores_normalized)),
            'user_id': user_id
        }
    
    @staticmethod
    def _softmax(x: np.ndarray) -> np.ndarray:
        """Compute softmax values"""
        exp_x = np.exp(x - np.max(x))
        return exp_x / exp_x.sum()
    
    @staticmethod
    def _sigmoid(x: np.ndarray) -> np.ndarray:
        """Compute sigmoid values"""
        return 1 / (1 + np.exp(-x))
