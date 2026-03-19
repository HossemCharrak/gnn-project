# Model Loader - Singleton Pattern
import os
import threading
from typing import Optional
import torch
import torch.nn as nn

from app.core.config import settings
from app.core.logging import get_logger
from app.core.exceptions import ModelNotLoadedException

logger = get_logger(__name__)


class ModelManager:
    """
    Singleton model manager.
    Ensures model is loaded once and shared across all requests.
    Thread-safe implementation.
    """
    
    _instance: Optional['ModelManager'] = None
    _lock: threading.Lock = threading.Lock()
    _model: Optional[nn.Module] = None
    _device: torch.device = None
    _is_loaded: bool = False
    
    def __new__(cls) -> 'ModelManager':
        """Singleton pattern - only one instance exists"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize manager (called once)"""
        if not self._is_loaded:
            self._setup_device()
    
    def _setup_device(self) -> None:
        """Configure compute device (CPU or CUDA)"""
        if settings.MODEL_DEVICE == "cuda" and torch.cuda.is_available():
            self._device = torch.device("cuda")
            logger.info(
                "GPU enabled",
                extra={"device": str(self._device), "gpu_name": torch.cuda.get_device_name(0)}
            )
        else:
            self._device = torch.device("cpu")
            logger.info("Using CPU for inference")
    
    def load_model(self) -> None:
        """
        Load model from disk.
        Called once at application startup.
        """
        if self._is_loaded:
            logger.warning("Model already loaded, skipping")
            return
        
        with self._lock:
            if self._is_loaded:  # Double-check locking
                return
            
            model_path = settings.MODEL_PATH
            
            if not os.path.exists(model_path):
                error_msg = f"Model file not found: {model_path}"
                logger.error(error_msg)
                raise FileNotFoundError(error_msg)
            
            try:
                logger.info(f"Loading model from {model_path}")
                
                # Load full checkpoint
                checkpoint = torch.load(
                    model_path,
                    map_location=self._device,
                    weights_only=False  # Need to load metadata
                )
                
                # Extract model config and state dict
                if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
                    state_dict = checkpoint['model_state_dict']
                    config = checkpoint.get('model_config', None)
                    logger.info(f"Model config: {config}")
                else:
                    # Fallback for old format (state_dict only)
                    state_dict = checkpoint
                    config = None
                
                # Initialize model architecture
                from app.ml.model_architecture import create_model
                self._model = create_model(config)
                
                # Load weights
                self._model.load_state_dict(state_dict)
                
                # Set to evaluation mode
                self._model.eval()
                
                # Move to device
                self._model.to(self._device)
                
                self._is_loaded = True
                
                logger.info(
                    "Model loaded successfully",
                    extra={
                        "device": str(self._device),
                        "model_path": model_path,
                        "parameters": sum(p.numel() for p in self._model.parameters())
                    }
                )
                
            except Exception as e:
                logger.error(f"Failed to load model: {str(e)}", exc_info=True)
                raise
    
    def get_model(self) -> nn.Module:
        """
        Get loaded model instance.
        Thread-safe access.
        """
        if not self._is_loaded or self._model is None:
            raise ModelNotLoadedException("Model not loaded. Call load_model() first.")
        return self._model
    
    def get_device(self) -> torch.device:
        """Get compute device"""
        return self._device
    
    def is_ready(self) -> bool:
        """Check if model is loaded and ready"""
        return self._is_loaded and self._model is not None
    
    def unload_model(self) -> None:
        """
        Unload model from memory.
        Useful for graceful shutdown.
        """
        with self._lock:
            if self._model is not None:
                del self._model
                self._model = None
                self._is_loaded = False
                
                # Clear CUDA cache if using GPU
                if self._device.type == "cuda":
                    torch.cuda.empty_cache()
                
                logger.info("Model unloaded")


# Global accessor (singleton)
model_manager = ModelManager()
