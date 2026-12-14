from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_session
from models import Task
from schemas import DeadlineStatsResponse
router = APIRouter(prefix='/stats', tags=['statistics'])
@router.get('/')
async def stats(db: AsyncSession = Depends(get_async_session)):
    tasks = (await db.scalars(select(Task))).all()
    quadrants = dict.fromkeys(('Q1','Q2','Q3','Q4'), 0)
    statuses = dict.fromkeys(('completed','pending'), 0)
    for task in tasks:
        quadrants[task.quadrant] += 1
        statuses['completed' if task.completed else 'pending'] += 1
    return {'total_tasks': len(tasks), 'by_quadrant': quadrants, 'by_status': statuses}
@router.get('/deadlines', response_model=list[DeadlineStatsResponse])
async def deadlines(db: AsyncSession = Depends(get_async_session)):
    return (await db.scalars(select(Task).where(Task.completed.is_(False)).order_by(Task.deadline_at, Task.id))).all()
