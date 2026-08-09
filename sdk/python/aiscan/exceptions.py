"""
KORRA AI SDK Exceptions
"""


class AIScanError(Exception):
    """Base exception for AIScan SDK"""
    pass


class APIError(AIScanError):
    """API error"""
    
    def __init__(self, message: str, status_code: int = None, response: dict = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response


class AuthenticationError(AIScanError):
    """Authentication error (401)"""
    pass


class RateLimitError(AIScanError):
    """Rate limit error (429)"""
    pass


class ValidationError(AIScanError):
    """Validation error (400)"""
    pass


class NotFoundError(AIScanError):
    """Not found error (404)"""
    pass
