# Custom Exceptions
from typing import Any, Dict, Optional


class APIException(Exception):
    """Base exception for API errors"""
    
    def __init__(
        self,
        message: str,
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class ModelNotLoadedException(APIException):
    """Raised when model is not loaded"""
    
    def __init__(self, message: str = "Model not loaded"):
        super().__init__(message=message, status_code=503)


class InvalidFileException(APIException):
    """Raised when uploaded file is invalid"""
    
    def __init__(self, message: str = "Invalid file", details: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, status_code=400, details=details)


class FileTooLargeException(APIException):
    """Raised when file exceeds size limit"""
    
    def __init__(self, max_size: int, actual_size: int):
        message = f"File too large. Max: {max_size} bytes, received: {actual_size} bytes"
        details = {"max_size": max_size, "actual_size": actual_size}
        super().__init__(message=message, status_code=413, details=details)


class UnsupportedFileTypeException(APIException):
    """Raised when file type is not supported"""
    
    def __init__(self, file_type: str, allowed_types: list):
        message = f"Unsupported file type: {file_type}"
        details = {"file_type": file_type, "allowed_types": allowed_types}
        super().__init__(message=message, status_code=415, details=details)


class PredictionException(APIException):
    """Raised when prediction fails"""
    
    def __init__(self, message: str = "Prediction failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, status_code=500, details=details)


class ValidationException(APIException):
    """Raised when validation fails"""
    
    def __init__(self, message: str = "Validation failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, status_code=422, details=details)


class InferenceException(APIException):
    """Raised when model inference fails"""
    
    def __init__(self, message: str = "Inference failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, status_code=500, details=details)


class PreprocessingException(APIException):
    """Raised when preprocessing fails"""
    
    def __init__(self, message: str = "Preprocessing failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, status_code=422, details=details)


class PredictionException(APIException):
    """Raised when prediction fails"""
    
    def __init__(self, message: str = "Prediction failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, status_code=500, details=details)
