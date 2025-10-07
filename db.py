from sqlalchemy.ext.asyncio import create_async_engine , AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel


DATABASE_URL = "sqlite+aiosqlite:///./students.db"

engine = create_async_engine(DATABASE_URL , echo = True , future = True)

AsyncSessionLocal = sessionmaker(engine , class_=AsyncSession , expire_on_commit=False)

async def get_session():
    async with AsyncSessionLocal() as session:
        yield session   # It gives hands to use session (Connection) to the handler 
        #And guarantee that the garbage collector won't get rid of the reference until the caller has finished
        #if we use return the session is actually given to the handler but the problem resides in the dangling reference

async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
