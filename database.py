import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from models.base import Base
load_dotenv()
url = os.environ['DATABASE_URL']
engine = create_async_engine(url, connect_args={'ssl': 'require'}, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)
async def get_async_session():
    async with AsyncSessionLocal() as session:
        yield session
get_db = get_async_session
async def init_db():
    from models import Task
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
