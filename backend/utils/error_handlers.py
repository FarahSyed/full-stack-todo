from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from slowapi.errors import RateLimitExceeded
from typing import Dict, Any
import logging
import traceback


# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Handle HTTP exceptions with detailed error responses
    """
    logger.error(f"HTTP Exception: {exc.status_code} - {exc.detail}")

    error_response = {
        "error": {
            "code": f"HTTP_{exc.status_code}",
            "message": str(exc.detail),
            "details": {
                "url": str(request.url),
                "method": request.method,
                "timestamp": __import__('datetime').datetime.utcnow().isoformat()
            }
        }
    }

    return JSONResponse(
        status_code=exc.status_code,
        content=error_response
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handle request validation errors with detailed feedback
    """
    logger.error(f"Validation Error: {exc.errors()}")

    errors = []
    for error in exc.errors():
        errors.append({
            "field": " -> ".join(str(loc) for loc in error['loc']),
            "message": error['msg'],
            "type": error['type']
        })

    error_response = {
        "error": {
            "code": "VALIDATION_ERROR",
            "message": "Invalid input data",
            "details": {
                "errors": errors,
                "url": str(request.url),
                "method": request.method,
                "timestamp": __import__('datetime').datetime.utcnow().isoformat()
            }
        }
    }

    return JSONResponse(
        status_code=422,  # Unprocessable Entity
        content=error_response
    )


async def rate_limit_exception_handler(request: Request, exc: RateLimitExceeded):
    """
    Handle rate limit exceeded errors with detailed feedback
    """
    logger.warning(f"Rate Limit Exceeded: {request.client.host} - {str(exc.detail)}")

    error_response = {
        "error": {
            "code": "RATE_LIMIT_EXCEEDED",
            "message": "Rate limit exceeded. Please try again later.",
            "details": {
                "retry_after": exc.retry_after,
                "limit": str(exc.limit),
                "url": str(request.url),
                "method": request.method,
                "timestamp": __import__('datetime').datetime.utcnow().isoformat()
            }
        }
    }

    return JSONResponse(
        status_code=429,  # Too Many Requests
        content=error_response
    )


async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle general exceptions with safe error reporting
    """
    logger.error(f"General Exception: {str(exc)}\n{traceback.format_exc()}")

    error_response = {
        "error": {
            "code": "INTERNAL_ERROR",
            "message": "An internal server error occurred",
            "details": {
                "url": str(request.url),
                "method": request.method,
                "timestamp": __import__('datetime').datetime.utcnow().isoformat()
            }
        }
    }

    # In production, don't expose detailed error info to clients
    if __import__('os').getenv("ENVIRONMENT") == "development":
        error_response["error"]["details"]["debug_info"] = str(exc)
        error_response["error"]["details"]["traceback"] = traceback.format_exc()

    return JSONResponse(
        status_code=500,
        content=error_response
    )