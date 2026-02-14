import jwt
from fastapi import HTTPException, Security, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
import os

# Security scheme for JWT Bearer token
security = HTTPBearer()

# Get the secret from environment variable
JWT_SECRET = os.getenv("BETTER_AUTH_SECRET", "your-super-secret-jwt-key-here-make-sure-it-is-long-and-random")
JWT_ALGORITHM = "HS256"
JWT_ISSUER = "todo-app"
JWT_AUDIENCE = "todo-api"


def verify_jwt(credentials: HTTPAuthorizationCredentials = Security(security)) -> dict:
    """
    Verify JWT token and return decoded payload with user information.

    Raises:
        HTTPException: If token is invalid, expired, or missing required claims

    Returns:
        dict: Decoded JWT payload containing userId, email, name
    """
    token = credentials.credentials

    try:
        # Decode and verify JWT
        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
            issuer=JWT_ISSUER,
            audience=JWT_AUDIENCE,
            options={
                "verify_signature": True,
                "verify_exp": True,
                "verify_iss": True,
                "verify_aud": True,
            }
        )

        # Validate required claims
        if "userId" not in payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing userId claim",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return payload

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token verification failed: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_user_id(credentials: HTTPAuthorizationCredentials = Security(security)) -> str:
    """
    Extract and return the user ID from JWT token.

    Returns:
        str: User ID from JWT claims
    """
    payload = verify_jwt(credentials)
    return payload["userId"]


def verify_user_ownership(
    user_id: str,
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> str:
    """
    Verify that the user_id in the URL matches the user_id in the JWT token.
    This prevents users from accessing other users' resources.

    Args:
        user_id: User ID from the URL path parameter
        credentials: JWT credentials from Authorization header

    Returns:
        str: Verified user ID

    Raises:
        HTTPException: If user_id doesn't match JWT claims
    """
    payload = verify_jwt(credentials)
    jwt_user_id = payload["userId"]

    if user_id != jwt_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: You can only access your own resources",
        )

    return jwt_user_id
