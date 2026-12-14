from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_session
from models import User, Task
from auth import get_current_admin

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users")
async def list_users(
    admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_async_session)
):
    result = await db.execute(
        select(
            User.id,
            User.nickname,
            User.email,
            User.role,
            func.count(Task.id).label("tasks_count")
        )
        .outerjoin(Task, Task.user_id == User.id)
        .group_by(User.id, User.nickname, User.email, User.role)
        .order_by(User.id)
    )

    return [dict(row) for row in result.mappings()]
