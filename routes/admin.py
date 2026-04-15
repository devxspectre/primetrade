from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database.model import get_db, Task, User, UserRole
from validations.task import TaskCreate, TaskUpdate, TaskResponse
from middlewares.auth import get_current_user, require_role
from utils.redis_service import redis_service
from utils.logger import logger

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/users", response_model=list[dict])
async def list_all_users(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    cache_key = "admin:users"
    logger.info("Admin listing all users")

    cached = await redis_service.get(cache_key)
    if cached:
        logger.debug(f"Cache hit for {cache_key}")
        return cached

    result = await db.execute(select(User))
    users = result.scalars().all()
    users_data = [
        {
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "role": u.role.value,
            "is_active": u.is_active,
            "created_at": u.created_at,
        }
        for u in users
    ]
    await redis_service.set(cache_key, users_data, expire=300)
    logger.debug(f"Cache set for {cache_key}")
    return users_data


@router.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task: TaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    assignee_id = task.assignee_id if task.assignee_id else current_user.id

    result = await db.execute(select(User).where(User.id == assignee_id))
    if not result.scalar_one_or_none():
        logger.warning(f"Assignee {assignee_id} not found")
        raise HTTPException(status_code=404, detail="Assignee not found")

    db_task = Task(title=task.title, description=task.description, user_id=assignee_id)
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    logger.info(f"Task {db_task.id} created by admin {current_user.id}")

    await redis_service.delete_pattern("admin:tasks*")
    return db_task


@router.get("/tasks", response_model=list[TaskResponse])
async def list_all_tasks(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    cache_key = "admin:tasks"
    logger.info("Admin listing all tasks")

    cached = await redis_service.get(cache_key)
    if cached:
        logger.debug(f"Cache hit for {cache_key}")
        return cached

    result = await db.execute(select(Task))
    tasks = result.scalars().all()
    tasks_data = [TaskResponse.model_validate(t).model_dump(mode="json") for t in tasks]
    await redis_service.set(cache_key, tasks_data, expire=300)
    logger.debug(f"Cache set for {cache_key}")
    return tasks_data


@router.put("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_update: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        logger.warning(f"Task {task_id} not found for update")
        raise HTTPException(status_code=404, detail="Task not found")

    if task_update.title is not None:
        task.title = task_update.title
    if task_update.description is not None:
        task.description = task_update.description
    if task_update.completed is not None:
        task.completed = task_update.completed

    await db.commit()
    await db.refresh(task)
    logger.info(f"Task {task_id} updated by admin {current_user.id}")

    await redis_service.delete_pattern("admin:tasks*")
    return task


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        logger.warning(f"Task {task_id} not found for deletion")
        raise HTTPException(status_code=404, detail="Task not found")

    await db.delete(task)
    await db.commit()
    logger.info(f"Task {task_id} deleted by admin {current_user.id}")

    await redis_service.delete_pattern("admin:tasks*")
    return None


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        logger.warning(f"User {user_id} not found for deletion")
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == current_user.id:
        logger.warning("Admin attempted to delete themselves")
        raise HTTPException(status_code=400, detail="Cannot delete yourself")

    await db.delete(user)
    await db.commit()
    logger.info(f"User {user_id} deleted by admin {current_user.id}")

    await redis_service.delete("admin:users")
    return None
