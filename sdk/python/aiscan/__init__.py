"""
KORRA AI Body Measurement SDK
Official Python SDK for the KORRA AI API
"""

from .client import Client
from .exceptions import (
    AIScanError,
    APIError,
    AuthenticationError,
    RateLimitError,
    ValidationError,
    NotFoundError,
)

__version__ = "1.0.0"
__all__ = [
    "Client",
    "AIScanError",
    "APIError",
    "AuthenticationError",
    "RateLimitError",
    "ValidationError",
    "NotFoundError",
]
