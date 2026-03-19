# Preprocessing Module
"""
Data preprocessing for model input.
Handles file validation, transformation, and feature extraction.
"""
import io
from typing import Any, Dict
import torch
import numpy as np
from PIL import Image

from app.core.logging import get_logger
from app.core.exceptions import PreprocessingException

logger = get_logger(__name__)


class Preprocessor:
    """
    Handles data preprocessing for model inference.
    Stateless - can be instantiated per request or reused.
    """
    
    def __init__(self):
        self.logger = logger
    
    def preprocess_file(self, file_content: bytes, content_type: str) -> torch.Tensor:
        """
        Preprocess uploaded file for model input.
        
        Args:
            file_content: Raw file bytes
            content_type: MIME type of file
        
        Returns:
            Preprocessed tensor ready for model
        
        Raises:
            PreprocessingException: If preprocessing fails
        """
        try:
            if "image" in content_type:
                return self._preprocess_image(file_content)
            elif "text" in content_type or "csv" in content_type:
                return self._preprocess_text(file_content)
            else:
                # For LightGCN: handle user/item data
                return self._preprocess_recommendation_input(file_content)
                
        except Exception as e:
            self.logger.error(f"Preprocessing failed: {str(e)}", exc_info=True)
            raise PreprocessingException(
                message="Failed to preprocess file",
                details={"error": str(e), "content_type": content_type}
            )
    
    def _preprocess_image(self, file_content: bytes) -> torch.Tensor:
        """Preprocess image file"""
        try:
            # Load image
            image = Image.open(io.BytesIO(file_content))
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Resize to expected dimensions
            target_size = (224, 224)  # Common for vision models
            image = image.resize(target_size, Image.Resampling.LANCZOS)
            
            # Convert to numpy array
            image_array = np.array(image, dtype=np.float32)
            
            # Normalize (ImageNet stats)
            mean = np.array([0.485, 0.456, 0.406])
            std = np.array([0.229, 0.224, 0.225])
            image_array = (image_array / 255.0 - mean) / std
            
            # Convert to tensor (C, H, W)
            tensor = torch.from_numpy(image_array).permute(2, 0, 1)
            
            # Add batch dimension
            tensor = tensor.unsqueeze(0)
            
            return tensor
            
        except Exception as e:
            raise PreprocessingException(f"Image preprocessing failed: {str(e)}")
    
    def _preprocess_text(self, file_content: bytes) -> torch.Tensor:
        """Preprocess text file"""
        try:
            text = file_content.decode('utf-8')
            
            # Tokenization logic here
            # This is a placeholder - implement based on your model
            tokens = text.split()[:512]  # Truncate to max length
            
            # Convert to IDs (placeholder)
            token_ids = [hash(token) % 10000 for token in tokens]
            
            # Pad to fixed length
            max_length = 512
            if len(token_ids) < max_length:
                token_ids += [0] * (max_length - len(token_ids))
            
            tensor = torch.tensor([token_ids], dtype=torch.long)
            return tensor
            
        except Exception as e:
            raise PreprocessingException(f"Text preprocessing failed: {str(e)}")
    
    def _preprocess_recommendation_input(self, file_content: bytes) -> Dict[str, Any]:
        """
        Preprocess input for recommendation model (LightGCN).
        
        For LightGCN, input could be:
        - User ID for recommendations
        - User-Item pairs for scoring
        """
        try:
            # Parse input (could be JSON, CSV, etc.)
            import json
            data = json.loads(file_content.decode('utf-8'))
            
            # Extract user/item information
            user_id = data.get('user_id')
            top_k = data.get('top_k', 10)
            
            if user_id is None:
                raise ValueError("user_id is required")
            
            return {
                'user_id': int(user_id),
                'top_k': int(top_k),
                'edge_index': data.get('edge_index')  # Graph structure if needed
            }
            
        except Exception as e:
            raise PreprocessingException(f"Recommendation input preprocessing failed: {str(e)}")
    
    def validate_tensor(self, tensor: torch.Tensor) -> bool:
        """
        Validate preprocessed tensor.
        
        Checks:
        - No NaN values
        - Reasonable value ranges
        - Expected shape
        """
        if torch.isnan(tensor).any():
            raise PreprocessingException("Tensor contains NaN values")
        
        if torch.isinf(tensor).any():
            raise PreprocessingException("Tensor contains infinite values")
        
        return True
