# Postprocessing Module
"""
Postprocessing and result formatting.
Transforms raw model outputs into user-friendly responses.
"""
from typing import Any, Dict, List
import numpy as np

from app.core.logging import get_logger

logger = get_logger(__name__)


class Postprocessor:
    """
    Handles output postprocessing.
    Formats raw predictions into structured responses.
    """
    
    def __init__(self):
        self.logger = logger
    
    def format_prediction(
        self,
        prediction: Any,
        confidence: float,
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Format prediction for API response.
        
        Args:
            prediction: Raw prediction from model
            confidence: Confidence score
            metadata: Additional metadata
        
        Returns:
            Formatted prediction dictionary
        """
        result = {
            'prediction': self._format_prediction_value(prediction),
            'confidence': round(float(confidence), 4),
            'confidence_level': self._get_confidence_level(confidence),
        }
        
        if metadata:
            result['metadata'] = metadata
        
        return result
    
    def _format_prediction_value(self, prediction: Any) -> Any:
        """
        Format prediction value based on type.
        """
        if isinstance(prediction, (np.ndarray, list)):
            return [self._format_single_value(p) for p in prediction]
        else:
            return self._format_single_value(prediction)
    
    def _format_single_value(self, value: Any) -> Any:
        """Format a single value"""
        if isinstance(value, (np.integer, int)):
            return int(value)
        elif isinstance(value, (np.floating, float)):
            return round(float(value), 4)
        elif isinstance(value, dict):
            return {k: self._format_single_value(v) for k, v in value.items()}
        else:
            return value
    
    def _get_confidence_level(self, confidence: float) -> str:
        """
        Convert numeric confidence to human-readable level.
        
        Thresholds:
        - >= 0.9: Very High
        - >= 0.7: High
        - >= 0.5: Medium
        - >= 0.3: Low
        - < 0.3: Very Low
        """
        if confidence >= 0.9:
            return "very_high"
        elif confidence >= 0.7:
            return "high"
        elif confidence >= 0.5:
            return "medium"
        elif confidence >= 0.3:
            return "low"
        else:
            return "very_low"
    
    def format_recommendations(
        self,
        recommendations: List[Dict[str, Any]],
        user_id: int
    ) -> Dict[str, Any]:
        """
        Format recommendation results.
        
        Args:
            recommendations: List of recommended items
            user_id: User ID
        
        Returns:
            Formatted recommendation response
        """
        return {
            'user_id': user_id,
            'recommendations': recommendations,
            'count': len(recommendations),
            'recommendation_quality': self._assess_quality(recommendations)
        }
    
    def _assess_quality(self, recommendations: List[Dict[str, Any]]) -> str:
        """
        Assess overall quality of recommendations.
        """
        if not recommendations:
            return "poor"
        
        avg_confidence = np.mean([r['confidence'] for r in recommendations])
        
        if avg_confidence >= 0.7:
            return "excellent"
        elif avg_confidence >= 0.5:
            return "good"
        elif avg_confidence >= 0.3:
            return "fair"
        else:
            return "poor"
