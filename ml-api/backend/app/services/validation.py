# Validation Service
"""
Input validation and sanitization.
"""
from typing import Optional
import mimetypes

from app.core.logging import get_logger
from app.core.exceptions import InvalidFileException
from app.core.config import settings

logger = get_logger(__name__)


class ValidationService:
    """
    Handles input validation.
    """
    
    ALLOWED_IMAGE_TYPES = {
        'image/jpeg',
        'image/jpg',
        'image/png',
        'image/webp',
        'image/bmp'
    }
    
    ALLOWED_TEXT_TYPES = {
        'text/plain',
        'text/csv',
        'application/json'
    }
    
    ALLOWED_TYPES = ALLOWED_IMAGE_TYPES | ALLOWED_TEXT_TYPES
    
    def __init__(self):
        self.logger = logger
        self.max_file_size = settings.MAX_FILE_SIZE
    
    def validate_file(
        self,
        filename: str,
        content_type: str,
        file_size: int
    ) -> None:
        """
        Validate uploaded file.
        
        Args:
            filename: Original filename
            content_type: MIME type
            file_size: File size in bytes
        
        Raises:
            InvalidFileException: If validation fails
        """
        # Validate size
        if file_size > self.max_file_size:
            raise InvalidFileException(
                message=f"File size exceeds maximum allowed size of {self.max_file_size} bytes",
                details={
                    "file_size": file_size,
                    "max_size": self.max_file_size
                }
            )
        
        if file_size == 0:
            raise InvalidFileException(
                message="File is empty",
                details={"file_size": 0}
            )
        
        # Validate content type
        if content_type not in self.ALLOWED_TYPES:
            raise InvalidFileException(
                message=f"File type not allowed: {content_type}",
                details={
                    "content_type": content_type,
                    "allowed_types": list(self.ALLOWED_TYPES)
                }
            )
        
        # Validate extension matches content type
        if filename:
            self._validate_extension(filename, content_type)
        
        self.logger.info(
            "File validation passed",
            extra={
                "filename": filename,
                "content_type": content_type,
                "size_bytes": file_size
            }
        )
    
    def _validate_extension(self, filename: str, content_type: str) -> None:
        """
        Validate that file extension matches content type.
        """
        # Get extension
        ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
        
        # Guess MIME type from extension
        guessed_type, _ = mimetypes.guess_type(filename)
        
        # Allow if no guess (better to allow than reject valid files)
        if guessed_type is None:
            return
        
        # Check if guessed type is compatible with provided type
        if not self._types_compatible(content_type, guessed_type):
            raise InvalidFileException(
                message=f"File extension '.{ext}' doesn't match content type '{content_type}'",
                details={
                    "extension": ext,
                    "content_type": content_type,
                    "guessed_type": guessed_type
                }
            )
    
    @staticmethod
    def _types_compatible(type1: str, type2: str) -> bool:
        """Check if two MIME types are compatible"""
        # Exact match
        if type1 == type2:
            return True
        
        # Handle jpeg/jpg
        if {type1, type2} == {'image/jpeg', 'image/jpg'}:
            return True
        
        # Same category (e.g., both image/*)
        cat1 = type1.split('/')[0]
        cat2 = type2.split('/')[0]
        return cat1 == cat2
    
    def validate_user_id(self, user_id: int) -> None:
        """
        Validate user ID.
        
        Args:
            user_id: User ID to validate
        
        Raises:
            ValueError: If user ID is invalid
        """
        if user_id < 0:
            raise ValueError("user_id must be non-negative")
        
        # Add additional validation if needed
        # E.g., check if user exists in database
    
    def validate_top_k(self, top_k: int) -> None:
        """
        Validate top_k parameter.
        
        Args:
            top_k: Number of recommendations
        
        Raises:
            ValueError: If top_k is invalid
        """
        if top_k < 1:
            raise ValueError("top_k must be at least 1")
        
        if top_k > 100:
            raise ValueError("top_k cannot exceed 100")


# Singleton instance
validation_service = ValidationService()
