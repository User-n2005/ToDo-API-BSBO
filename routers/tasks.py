
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_session
from models import Task, User
from auth import get_current_user
from schemas import TaskCreate, TaskUpdate, TaskResponse
from utils import calculate_urgency, determine_quadrant

router = APIRouter(prefix="/tasks", tags=["tasks"])


def recalculate(task):
    task.is_urgent = calculate_urgency(task.deadline_at)
    task.quadrant = determine_quadrant(
        task.is_important, task.is_urgent
    )


async def find_task(task_id, db, user):
    task = await db.get(Task, task_id)
    if task is None or task.user_id != user.id:
        raise HTTPException(404, "Задача не найдена")
    return task


async def fetch(db, user, *conditions):
    result = await db.scalars(
        select(Task).where(Task.user_id == user.id, *conditions).order_by(Task.id)
    )
    return result.all()


@router.get("", response_model=list[TaskResponse])
async def all_tasks(db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)):
    return await fetch(db, user)


@router.get("/today", response_model=list[TaskResponse])
async def today(db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)):
    current_date = datetime.now(timezone.utc).date()
    return await fetch(
        db, user,
        Task.deadline_at == current_date,
        Task.completed.is_(False)
    )


@router.get("/quadrant/{quadrant}", response_model=list[TaskResponse])
async def by_quadrant(
    quadrant: str,
    db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)
):
    if quadrant not in ("Q1", "Q2", "Q3", "Q4"):
        raise HTTPException(400, "Неверный квадрант")

    return await fetch(db, user, Task.quadrant == quadrant)


@router.get("/search", response_model=list[TaskResponse])
async def search(
    q: str = Query(min_length=2),
    db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)
):
    pattern = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    tasks = await fetch(
        db, user,
        or_(
            Task.title.ilike(pattern, escape="\\"),
            Task.description.ilike(pattern, escape="\\")
        )
    )
    if not tasks:
        raise HTTPException(404, "Ничего не найдено")
    return tasks


@router.get("/status/{status}", response_model=list[TaskResponse])
async def by_status(
    status: str,
    db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)
):
    if status not in ("completed", "pending"):
        raise HTTPException(404, "Недопустимый статус")

    return await fetch(db, user, Task.completed == (status == "completed"))


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)
):
    return await find_task(task_id, db, user)


@router.post("/", status_code=201, response_model=TaskResponse)
async def create(
    data: TaskCreate,
    db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)
):
    task = Task(**data.model_dump(), completed=False, user_id=user.id)
    recalculate(task)

    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


@router.put("/{task_id}", response_model=TaskResponse)
async def update(
    task_id: int,
    data: TaskUpdate,
    db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)
):
    task = await find_task(task_id, db, user)
    changes = data.model_dump(exclude_unset=True)

    if "completed" in changes and changes["completed"] != task.completed:
        task.completed_at = (
            datetime.now(timezone.utc)
            if changes["completed"] else None
        )

    for key, value in changes.items():
        setattr(task, key, value)

    recalculate(task)

    await db.commit()
    await db.refresh(task)
    return task


@router.patch("/{task_id}/complete", response_model=TaskResponse)
async def complete(
    task_id: int,
    db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)
):
    return await update(task_id, TaskUpdate(completed=True), db, user)


@router.delete("/{task_id}")
async def delete(
    task_id: int,
    db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)
):
    task = await find_task(task_id, db, user)
    await db.delete(task)
    await db.commit()
    return {"message": "Задача удалена"}

