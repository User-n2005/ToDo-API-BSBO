
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from database import engine, init_db, get_async_session
from routers import tasks, stats
from scheduler import start_scheduler, update_task_urgency


@asynccontextmanager
async def lifespan(app):
    await init_db()

    await update_task_urgency()
    scheduler = start_scheduler()

    try:
        yield
    finally:
        scheduler.shutdown()
        await engine.dispose()


app = FastAPI(
    title="ToDo List API",
    version="2.1.0",
    lifespan=lifespan
)

app.include_router(tasks.router, prefix="/api/v2")
app.include_router(stats.router, prefix="/api/v2")


@app.get("/")
async def root():
    return {
        "version": "2.1.0",
        "database": "PostgreSQL (Supabase)",
        "docs": "/docs"
    }


@app.get("/health")
async def health(db: AsyncSession = Depends(get_async_session)):
    await db.execute(text("SELECT 1"))
    return {
        "status": "healthy",
        "database": "connected"
    }
