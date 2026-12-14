from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from database import engine, init_db, get_async_session
from routers import tasks, stats
@asynccontextmanager
async def lifespan(app):
    await init_db()
    yield
    await engine.dispose()
app = FastAPI(title='ToDo лист API', version='2.0.0', lifespan=lifespan)
app.include_router(tasks.router, prefix='/api/v2')
app.include_router(stats.router, prefix='/api/v2')
@app.get('/')
async def root():
    return {'version':'2.0.0','database':'PostgreSQL (Supabase)','docs':'/docs'}
@app.get('/health')
async def health(db: AsyncSession = Depends(get_async_session)):
    await db.execute(text('SELECT 1'))
    return {'status':'healthy','database':'connected'}
