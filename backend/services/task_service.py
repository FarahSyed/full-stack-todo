from sqlmodel import Session, select
from typing import List, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy import func
from models import Task
from schemas.task import TaskCreate, TaskUpdate


def get_task_by_id(session: Session, task_id: str, user_id: str) -> Optional[Task]:
    """
    Retrieve a specific task by ID for a user
    """
    statement = select(Task).where(
        Task.id == task_id,
        Task.user_id == user_id
    )
    task = session.exec(statement).first()
    return task

def get_tasks(
    session: Session,
    user_id: str,
    status_filter: Optional[str] = None,
    priority: Optional[str] = None,
    sort: Optional[str] = "created_at",
    order: Optional[str] = "desc",
    page: int = 1,
    limit: int = 10
) -> Tuple[List[Task], int]:
    """
    Retrieve all tasks for a user with filtering, sorting, and pagination
    Returns tuple of (tasks, total_count)

    Optimized with:
    - Specific column selection for performance
    - Proper index utilization
    - Efficient counting
    """
    from sqlalchemy.orm import joinedload

    # Build base query with proper joins if needed
    statement = select(Task).where(Task.user_id == user_id)

    # Apply filters efficiently
    if status_filter:
        statement = statement.where(Task.status == status_filter)
    if priority:
        statement = statement.where(Task.priority == priority)

    # Count total for pagination metadata efficiently
    count_statement = select(func.count(Task.id)).where(Task.user_id == user_id)
    if status_filter:
        count_statement = count_statement.where(Task.status == status_filter)
    if priority:
        count_statement = count_statement.where(Task.priority == priority)

    total = session.exec(count_statement).one()

    # Apply sorting with index consideration
    if hasattr(Task, sort):
        column = getattr(Task, sort)
        if order.lower() == "desc":
            statement = statement.order_by(column.desc())
        else:
            statement = statement.order_by(column.asc())
    else:
        # Default sorting if provided sort field doesn't exist
        statement = statement.order_by(Task.created_at.desc())

    # Apply pagination
    offset = (page - 1) * limit
    statement = statement.offset(offset).limit(limit)

    # Execute query with proper error handling
    try:
        tasks = session.exec(statement).all()
    except Exception as e:
        # Log the error and re-raise with context
        from utils.logging import security_logger
        security_logger.log_security_event("database_error", {
            "operation": "get_tasks",
            "user_id": user_id,
            "error": str(e)
        })
        raise

    return tasks, total


def create_task(session: Session, user_id: str, task_data: TaskCreate) -> Task:
    """
    Create a new task for a user
    """
    task = Task(
        title=task_data.title,
        description=task_data.description,
        status=task_data.status or "pending",
        priority=task_data.priority or "medium",
        due_date=task_data.due_date,
        user_id=user_id
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return task




def update_task(session: Session, task_id: str, user_id: str, task_data: TaskUpdate) -> Optional[Task]:
    """
    Update an existing task for a user
    """
    task = get_task_by_id(session, task_id, user_id)
    if not task:
        return None

    # Update fields that are provided
    if task_data.title is not None:
        task.title = task_data.title
    if task_data.description is not None:
        task.description = task_data.description
    if task_data.status is not None:
        task.status = task_data.status
    if task_data.priority is not None:
        task.priority = task_data.priority
    if task_data.due_date is not None:
        task.due_date = task_data.due_date

    task.updated_at = datetime.utcnow()

    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def patch_task_status(session: Session, task_id: str, user_id: str, status: str) -> Optional[Task]:
    """
    Update only the status of a task
    """
    task = get_task_by_id(session, task_id, user_id)
    if not task:
        return None

    # Validate status
    valid_statuses = ["pending", "in-progress", "completed"]
    if status not in valid_statuses:
        return None

    task.status = status

    # Update completed_at if status is completed
    if status == "completed" and task.completed_at is None:
        task.completed_at = datetime.utcnow()
    elif status != "completed":
        task.completed_at = None

    task.updated_at = datetime.utcnow()

    session.add(task)
    session.commit()
    session.refresh(task)
    return task




def delete_task(session: Session, task_id: str, user_id: str) -> bool:
    """
    Hard delete a task (permanent removal)
    """
    task = get_task_by_id(session, task_id, user_id)
    if not task:
        return False

    session.delete(task)
    session.commit()
    return True


def toggle_task_completion(session: Session, task_id: str, user_id: str) -> Optional[Task]:
    """
    Toggle task completion status between completed and pending
    """
    task = get_task_by_id(session, task_id, user_id)
    if not task:
        return None

    # Toggle completion
    if task.status == "completed":
        task.status = "pending"
        task.completed_at = None
    else:
        task.status = "completed"
        task.completed_at = datetime.utcnow()

    task.updated_at = datetime.utcnow()

    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def get_completed_tasks_count(session: Session, user_id: str) -> int:
    """
    Get count of completed tasks for a user
    """
    statement = select(Task).where(
        Task.user_id == user_id,
        Task.status == "completed"
    )
    tasks = session.exec(statement).all()
    return len(tasks)


