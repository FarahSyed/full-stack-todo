from datetime import datetime, timedelta
from typing import Optional
from sqlmodel import Session
from ..models import RefreshToken
from ..db import get_session
from sqlalchemy.exc import SQLAlchemyError


class SessionManager:
    """
    Manages user sessions and refresh token lifecycle
    """

    @staticmethod
    def is_token_expired(expires_at: datetime) -> bool:
        """
        Check if a refresh token has expired
        """
        return datetime.utcnow() > expires_at

    @staticmethod
    def is_token_revoked(revoked_at: Optional[datetime]) -> bool:
        """
        Check if a refresh token has been revoked
        """
        return revoked_at is not None

    @staticmethod
    def cleanup_expired_tokens(session: Session) -> int:
        """
        Remove expired refresh tokens from the database
        """
        from sqlmodel import select

        expired_tokens_query = select(RefreshToken).where(
            RefreshToken.expires_at < datetime.utcnow()
        )

        expired_tokens = session.exec(expired_tokens_query).all()

        # Delete expired tokens
        count = 0
        for token in expired_tokens:
            session.delete(token)
            count += 1

        session.commit()
        return count

    @staticmethod
    def revoke_token(session: Session, token_hash: str) -> bool:
        """
        Revoke a specific refresh token
        """
        from sqlmodel import select

        token_query = select(RefreshToken).where(
            RefreshToken.token_hash == token_hash
        )

        token = session.exec(token_query).first()

        if token:
            token.revoked_at = datetime.utcnow()
            session.add(token)
            session.commit()
            return True

        return False

    @staticmethod
    def revoke_all_user_tokens(session: Session, user_id: str) -> int:
        """
        Revoke all refresh tokens for a specific user (used for logout)
        """
        from sqlmodel import select

        tokens_query = select(RefreshToken).where(
            RefreshToken.user_id == user_id
        )

        tokens = session.exec(tokens_query).all()

        count = 0
        for token in tokens:
            token.revoked_at = datetime.utcnow()
            session.add(token)
            count += 1

        session.commit()
        return count

    @staticmethod
    def rotate_refresh_token(session: Session, old_token_hash: str) -> bool:
        """
        Rotate a refresh token by revoking the old one and returning success
        New token generation should be handled by Better Auth
        """
        return SessionManager.revoke_token(session, old_token_hash)

    @staticmethod
    def get_active_tokens_for_user(session: Session, user_id: str) -> int:
        """
        Get count of active (non-expired, non-revoked) tokens for a user
        """
        from sqlmodel import select

        active_tokens_query = select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.expires_at > datetime.utcnow(),
            RefreshToken.revoked_at.is_(None)
        )

        active_tokens = session.exec(active_tokens_query).all()
        return len(active_tokens)