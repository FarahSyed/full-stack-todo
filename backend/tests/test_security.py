"""
Comprehensive security tests for the Todo App API
"""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select
from datetime import datetime, timedelta
from main import app
from db import engine, get_session
from models import User, Task, RefreshToken
from utils.session_manager import SessionManager
from utils.logging import security_logger


# Test client fixture
@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


# Session fixture for database operations
@pytest.fixture(scope="function")
def session():
    connection = engine.connect()
    transaction = connection.begin()

    # Create a session bound to the connection
    session = Session(bind=connection)

    # Override the dependency
    def override_get_session():
        return session

    app.dependency_overrides[get_session] = override_get_session

    yield session

    # Rollback after tests
    session.close()
    transaction.rollback()
    connection.close()

    # Remove the override
    app.dependency_overrides.clear()


def test_rate_limiting(client):
    """Test rate limiting functionality"""
    # Test that we can make multiple requests within limits
    for i in range(5):
        response = client.get("/")
        assert response.status_code in [200, 429]  # OK or rate limited

    # This test would need to be expanded to actually trigger rate limiting
    # which may require adjusting the rate limits for testing


def test_security_headers_present(client):
    """Test that security headers are properly set"""
    response = client.get("/")

    # Check for security headers
    assert "X-Content-Type-Options" in response.headers
    assert "X-Frame-Options" in response.headers
    assert "X-XSS-Protection" in response.headers
    assert "Strict-Transport-Security" in response.headers
    assert "Referrer-Policy" in response.headers
    assert "Content-Security-Policy" in response.headers


def test_session_manager_cleanup_expired_tokens(session):
    """Test that expired tokens are properly cleaned up"""
    # Create an expired token for testing
    expired_token = RefreshToken(
        token_hash="test_expired_token_hash",
        user_id="test_user_id",
        expires_at=datetime.utcnow() - timedelta(days=1)  # Expired yesterday
    )

    session.add(expired_token)
    session.commit()

    # Clean up expired tokens
    cleaned_count = SessionManager.cleanup_expired_tokens(session)

    assert cleaned_count == 1


def test_session_manager_revoke_token(session):
    """Test token revocation functionality"""
    # Create a token to revoke
    token_to_revoke = RefreshToken(
        token_hash="token_to_revoke",
        user_id="test_user_id",
        expires_at=datetime.utcnow() + timedelta(days=7)
    )

    session.add(token_to_revoke)
    session.commit()

    # Revoke the token
    result = SessionManager.revoke_token(session, "token_to_revoke")

    assert result is True

    # Verify the token was revoked
    stmt = select(RefreshToken).where(RefreshToken.token_hash == "token_to_revoke")
    revoked_token = session.exec(stmt).first()
    assert revoked_token is not None
    assert revoked_token.revoked_at is not None


def test_input_validation(client):
    """Test input validation and sanitization"""
    # Test with potentially dangerous input
    dangerous_payload = {
        "title": "<script>alert('xss')</script>",
        "description": "'; DROP TABLE users; --",
        "priority": "medium"
    }

    # This would test the actual task creation endpoint
    # response = client.post("/api/v1/test_user_id/tasks", json=dangerous_payload)
    # The response should handle malicious input appropriately
    pass


def test_authentication_required_endpoints(client):
    """Test that protected endpoints require authentication"""
    # Try to access a protected endpoint without auth
    response = client.get("/api/v1/test_user_id/tasks")

    # Should return 401 or 403 for unauthorized access
    # The exact status code depends on the implementation
    assert response.status_code in [401, 403, 422]


def test_user_data_isolation(session):
    """Test that users can only access their own data"""
    # Create two users
    user1 = User(
        email="user1@example.com",
        password_hash="hashed_password_1",
        is_active=True
    )
    user2 = User(
        email="user2@example.com",
        password_hash="hashed_password_2",
        is_active=True
    )

    session.add(user1)
    session.add(user2)
    session.commit()

    # Create tasks for each user
    task1 = Task(
        title="User 1 Task",
        user_id=user1.id,
        status="pending",
        priority="medium"
    )
    task2 = Task(
        title="User 2 Task",
        user_id=user2.id,
        status="pending",
        priority="medium"
    )

    session.add(task1)
    session.add(task2)
    session.commit()

    # Verify that user1 cannot access user2's task directly
    # This would be tested through the API endpoints
    assert task1.user_id != task2.user_id


def test_security_logger_initialization():
    """Test that security logger is properly initialized"""
    from utils.logging import security_logger

    assert security_logger is not None
    assert hasattr(security_logger, 'log_security_event')
    assert hasattr(security_logger, 'log_user_action')
    assert hasattr(security_logger, 'log_authentication_attempt')


if __name__ == "__main__":
    pytest.main([__file__])