from sqlmodel import Session, select
from datetime import datetime
from typing import List
from ..models import RefreshToken


def cleanup_expired_refresh_tokens(session: Session) -> int:
    """
    Remove expired refresh tokens from the database
    """
    # Find expired tokens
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


def revoke_refresh_token(session: Session, token_hash: str) -> bool:
    """
    Revoke a specific refresh token by setting its revoked_at timestamp
    """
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


def revoke_all_user_tokens(session: Session, user_id: str) -> int:
    """
    Revoke all refresh tokens for a specific user
    """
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