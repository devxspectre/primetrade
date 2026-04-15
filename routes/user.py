from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database.model import get_db, Task, User
from validations.task import TaskUpdate, TaskResponse
from middlewares.auth import get_current_user
from utils.redis_service import redis_service
from utils.logger import logger

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("/", response_model=list[TaskResponse])
async def list_tasks(
    db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)
):
    cache_key = f"tasks:user:{current_user.id}"
    logger.info(f"Listing tasks for user {current_user.id}")

    cached = await redis_service.get(cache_key)
    if cached:
        logger.debug(f"Cache hit for {cache_key}")
        return cached

    result = await db.execute(select(Task).where(Task.user_id == current_user.id))
    tasks = result.scalars().all()
    tasks_data = [TaskResponse.model_validate(t).model_dump(mode="json") for t in tasks]
    await redis_service.set(cache_key, tasks_data, expire=300)
    logger.debug(f"Cache set for {cache_key}")
    return tasks


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cache_key = f"task:{task_id}:user:{current_user.id}"
    logger.info(f"Getting task {task_id} for user {current_user.id}")

    cached = await redis_service.get(cache_key)
    if cached:
        logger.debug(f"Cache hit for {cache_key}")
        return cached

    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        logger.warning(f"Task {task_id} not found")
        raise HTTPException(status_code=404, detail="Task not found")
    if task.user_id != current_user.id:
        logger.warning(
            f"Unauthorized access attempt to task {task_id} by user {current_user.id}"
        )
        raise HTTPException(status_code=403, detail="Not authorized")

    task_data = TaskResponse.model_validate(task).model_dump(mode="json")
    await redis_service.set(cache_key, task_data, expire=300)
    logger.debug(f"Cache set for {cache_key}")
    return task


@router.patch("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        logger.warning(f"Task {task_id} not found for completion")
        raise HTTPException(status_code=404, detail="Task not found")
    if task.user_id != current_user.id:
        logger.warning(
            f"Unauthorized completion attempt to task {task_id} by user {current_user.id}"
        )
        raise HTTPException(status_code=403, detail="Not authorized")

    task.completed = True
    await db.commit()
    await db.refresh(task)
    logger.info(f"Task {task_id} completed by user {current_user.id}")

    await redis_service.delete(f"tasks:user:{current_user.id}")
    await redis_service.delete(f"task:{task_id}:user:{current_user.id}")
    return task
