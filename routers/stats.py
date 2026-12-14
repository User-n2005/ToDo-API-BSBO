
from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy import select, func, case, cast, Date
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_session
from models import Task, User
from auth import get_current_user
from schemas import DeadlineStatsResponse, TimingStatsResponse

router = APIRouter(prefix="/stats", tags=["statistics"])


@router.get("/")
async def stats(db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)):
    total = await db.scalar(select(func.count(Task.id)).where(Task.user_id == user.id))

    result = await db.execute(
        select(Task.quadrant, func.count(Task.id)).where(Task.user_id == user.id)
        .group_by(Task.quadrant)
    )

    quadrants = dict.fromkeys(("Q1", "Q2", "Q3", "Q4"), 0)

    for quadrant, count in result:
        quadrants[quadrant] = count

    result = await db.execute(
        select(
            func.count(case((Task.completed.is_(True), 1))),
            func.count(case((Task.completed.is_(False), 1)))
        ).select_from(Task).where(Task.user_id == user.id)
    )

    completed, pending = result.one()

    return {
        "total_tasks": total,
        "by_quadrant": quadrants,
        "by_status": {
            "completed": completed,
            "pending": pending
        }
    }


@router.get("/deadlines", response_model=list[DeadlineStatsResponse])
async def deadlines(db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)):
    result = await db.scalars(
        select(Task).where(Task.user_id == user.id)
        .where(
            Task.completed.is_(False),
            Task.deadline_at.is_not(None)
        )
        .order_by(Task.deadline_at, Task.id)
    )
    return result.all()


@router.get("/timing", response_model=TimingStatsResponse)
async def timing(db: AsyncSession = Depends(get_async_session), user: User = Depends(get_current_user)):
    today = datetime.now(timezone.utc).date()

    completed_date = cast(
        func.timezone("UTC", Task.completed_at), Date
    )

    statement = select(
        func.count(case((
            Task.completed.is_(True)
            & (completed_date <= Task.deadline_at), 1
        ))).label("completed_on_time"),

        func.count(case((
            Task.completed.is_(True)
            & (completed_date > Task.deadline_at), 1
        ))).label("completed_late"),

        func.count(case((
            Task.completed.is_(False)
            & (Task.deadline_at >= today), 1
        ))).label("on_plan_pending"),

        func.count(case((
            Task.completed.is_(False)
            & (Task.deadline_at < today), 1
        ))).label("overtime_pending")

    ).select_from(Task).where(Task.user_id == user.id)

    result = await db.execute(statement)
    row = result.one()

    return TimingStatsResponse(
        completed_on_time=row.completed_on_time,
        completed_late=row.completed_late,
        on_plan_pending=row.on_plan_pending,
        overtime_pending=row.overtime_pending
    )

