from fastapi import APIRouter, Depends, HTTPException, status, Query, Security
from fastapi.security import HTTPAuthorizationCredentials
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlmodel import Session
from typing import List, Optional
from starlette.requests import Request
from models import Task
from schemas.task import TaskRead, TaskCreate, TaskUpdate, TaskListResponse, PaginationInfo
from db import get_session
from services.task_service import (
    get_tasks as service_get_tasks,
    create_task as service_create_task,
    get_task_by_id as service_get_task_by_id,
    update_task as service_update_task,
    patch_task_status as service_patch_task_status,
    delete_task as service_delete_task,
    toggle_task_completion as service_toggle_task_completion
)
from utils.jwt_auth import verify_jwt, security

# Initialize limiter
limiter = Limiter(key_func=get_remote_address)

router = APIRouter()


@router.get("/{user_id}/tasks", response_model=TaskListResponse)
@limiter.limit("100 per hour")
def get_user_tasks(
    request: Request,
    user_id: str,
    session: Session = Depends(get_session),
    credentials: HTTPAuthorizationCredentials = Security(security),
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    sort: Optional[str] = Query("created_at"),
    order: Optional[str] = Query("desc"),
    page: int = Query(1, ge=1),
    limit: int = Query(10, le=100)
):
    """
    List all tasks for the authenticated user with pagination.
    User ID in URL must match JWT token.
    """
    # Verify JWT and check user ownership
    from utils.jwt_auth import verify_jwt
    payload = verify_jwt(credentials)
    jwt_user_id = payload["userId"]

    if user_id != jwt_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: You can only access your own resources",
        )

    tasks, total = service_get_tasks(
        session=session,
        user_id=jwt_user_id,
        status_filter=status,
        priority=priority,
        sort=sort,
        order=order,
        page=page,
        limit=limit
    )

    total_pages = (total + limit - 1) // limit  # Ceiling division

    pagination_info = PaginationInfo(
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages
    )

    return TaskListResponse(
        tasks=tasks,
        pagination=pagination_info
    )


@router.post("/{user_id}/tasks", response_model=TaskRead)
@limiter.limit("50 per hour")
def create_user_task(
    request: Request,
    user_id: str,
    task: TaskCreate,
    session: Session = Depends(get_session),
    credentials: HTTPAuthorizationCredentials = Security(security)
):
    """
    Create a new task for the authenticated user.
    User ID in URL must match JWT token.
    """
    from utils.jwt_auth import verify_jwt
    payload = verify_jwt(credentials)
    jwt_user_id = payload["userId"]

    if user_id != jwt_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: You can only access your own resources",
        )

    db_task = service_create_task(session=session, user_id=jwt_user_id, task_data=task)
    return db_task


@router.get("/{user_id}/tasks/{id}", response_model=TaskRead)
@limiter.limit("100 per hour")
def get_user_task(
    request: Request,
    user_id: str,
    id: str,
    session: Session = Depends(get_session),
    credentials: HTTPAuthorizationCredentials = Security(security)
):
    """
    Get task details for the authenticated user.
    User ID in URL must match JWT token.
    """
    from utils.jwt_auth import verify_jwt
    payload = verify_jwt(credentials)
    jwt_user_id = payload["userId"]

    if user_id != jwt_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: You can only access your own resources",
        )

    task = service_get_task_by_id(session=session, task_id=id, user_id=jwt_user_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return task


@router.put("/{user_id}/tasks/{id}", response_model=TaskRead)
@limiter.limit("50 per hour")
def update_user_task(
    request: Request,
    user_id: str,
    id: str,
    task_update: TaskUpdate,
    session: Session = Depends(get_session),
    credentials: HTTPAuthorizationCredentials = Security(security)
):
    """
    Update a task for the authenticated user.
    User ID in URL must match JWT token.
    """
    from utils.jwt_auth import verify_jwt
    payload = verify_jwt(credentials)
    jwt_user_id = payload["userId"]

    if user_id != jwt_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: You can only access your own resources",
        )

    updated_task = service_update_task(
        session=session,
        task_id=id,
        user_id=jwt_user_id,
        task_data=task_update
    )
    if not updated_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return updated_task


@router.delete("/{user_id}/tasks/{id}")
@limiter.limit("30 per hour")
def delete_user_task(
    request: Request,
    user_id: str,
    id: str,
    session: Session = Depends(get_session),
    credentials: HTTPAuthorizationCredentials = Security(security)
):
    """
    Delete a task for the authenticated user (hard delete).
    User ID in URL must match JWT token.
    """
    from utils.jwt_auth import verify_jwt
    payload = verify_jwt(credentials)
    jwt_user_id = payload["userId"]

    if user_id != jwt_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: You can only access your own resources",
        )

    success = service_delete_task(session=session, task_id=id, user_id=jwt_user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return {"message": "Task deleted successfully"}


@router.patch("/{user_id}/tasks/{id}/status", response_model=TaskRead)
@limiter.limit("50 per hour")
def update_task_status(
    request: Request,
    user_id: str,
    id: str,
    task_status: dict,
    session: Session = Depends(get_session),
    credentials: HTTPAuthorizationCredentials = Security(security)
):
    """
    Update task status for the authenticated user.
    User ID in URL must match JWT token.
    """
    from utils.jwt_auth import verify_jwt
    payload = verify_jwt(credentials)
    jwt_user_id = payload["userId"]

    if user_id != jwt_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: You can only access your own resources",
        )

    status_value = task_status.get("status")
    if not status_value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status field is required"
        )

    updated_task = service_patch_task_status(
        session=session,
        task_id=id,
        user_id=jwt_user_id,
        status=status_value
    )

    if not updated_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return updated_task


@router.patch("/{user_id}/tasks/{id}/complete", response_model=TaskRead)
@limiter.limit("50 per hour")
def toggle_task_complete(
    request: Request,
    user_id: str,
    id: str,
    session: Session = Depends(get_session),
    credentials: HTTPAuthorizationCredentials = Security(security)
):
    """
    Toggle task completion status between completed and pending.
    User ID in URL must match JWT token.
    """
    from utils.jwt_auth import verify_jwt
    payload = verify_jwt(credentials)
    jwt_user_id = payload["userId"]

    if user_id != jwt_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: You can only access your own resources",
        )

    updated_task = service_toggle_task_completion(
        session=session,
        task_id=id,
        user_id=jwt_user_id
    )

    if not updated_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return updated_task