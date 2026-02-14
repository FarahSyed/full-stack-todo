from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional, TYPE_CHECKING
import uuid


# Helper function to generate UUIDs
def generate_uuid():
    return str(uuid.uuid4())

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: str = Field(default_factory=generate_uuid, primary_key=True)
    email: str = Field(unique=True, nullable=False, max_length=255)
    password_hash: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})
    is_active: bool = Field(default=True)

    # Relationship to tasks
    tasks: list["Task"] = Relationship(back_populates="user")

    # Indexes for efficient lookups should be created separately via Alembic migrations


class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: str = Field(default_factory=generate_uuid, primary_key=True)
    title: str = Field(nullable=False, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    status: str = Field(default="pending", max_length=20)  # Values: 'pending', 'in-progress', 'completed'
    priority: str = Field(default="medium", max_length=10)  # Values: 'low', 'medium', 'high'
    due_date: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})
    completed_at: Optional[datetime] = Field(default=None)

    # Foreign key to User
    user_id: str = Field(foreign_key="users.id", nullable=False)

    # Relationship to user
    user: User = Relationship(back_populates="tasks")

    # Indexes for efficient filtering and sorting should be created separately
    # For SQLModel, indexes are typically created via Alembic migrations


class RefreshToken(SQLModel, table=True):
    __tablename__ = "refresh_tokens"

    id: str = Field(default_factory=generate_uuid, primary_key=True)
    token_hash: str = Field(nullable=False, max_length=255)  # Store hashed token
    user_id: str = Field(foreign_key="users.id", nullable=False)
    expires_at: datetime = Field(nullable=False)  # Token expiration time (7 days from creation)
    revoked_at: Optional[datetime] = Field(default=None)  # When token was revoked
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_used_at: Optional[datetime] = Field(default=None)  # For rotation tracking

    # Relationship to user
    user: User = Relationship()

    # Indexes for efficient lookups should be created separately via Alembic migrations