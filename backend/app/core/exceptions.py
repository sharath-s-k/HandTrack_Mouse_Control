"""
Custom Exception Classes
"""

class AppException(Exception):
    """Base application exception"""
    def __init__(self, message: str, status_code: int = 400, detail: str = None):
        self.message = message
        self.status_code = status_code
        self.detail = detail
        super().__init__(self.message)

class AuthenticationError(AppException):
    """Authentication related errors"""
    def __init__(self, message: str = "Authentication failed", detail: str = None):
        super().__init__(message, status_code=401, detail=detail)

class AuthorizationError(AppException):
    """Authorization related errors"""
    def __init__(self, message: str = "Insufficient permissions", detail: str = None):
        super().__init__(message, status_code=403, detail=detail)

class NotFoundError(AppException):
    """Resource not found errors"""
    def __init__(self, message: str = "Resource not found", detail: str = None):
        super().__init__(message, status_code=404, detail=detail)

class ValidationError(AppException):
    """Validation errors"""
    def __init__(self, message: str = "Validation error", detail: str = None):
        super().__init__(message, status_code=422, detail=detail)

class DatabaseError(AppException):
    """Database related errors"""
    def __init__(self, message: str = "Database error", detail: str = None):
        super().__init__(message, status_code=500, detail=detail)

