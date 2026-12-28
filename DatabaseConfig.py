
from sqlalchemy.ext.asyncio import AsyncEngine,AsyncSession,async_sessionmaker,create_async_engine
from .Media.media import Base
class Database:
    def __init__(self):
        self.engine:AsyncEngine | None = None
        self.session:async_sessionmaker[AsyncSession] | None = None


    async def connect(self,url:str):
        self.engine=create_async_engine(
            url,
            pool_size=10,
            max_overflow=5,
            pool_pre_ping=True
        )
        self.session = async_sessionmaker(
            bind=self.engine,
            expire_on_commit=False
        )
        await self.create_tables()

    async def create_tables(self):
        if self.engine is None:
            raise RuntimeError("Call connect() first")
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def disconnect(self):
        if self.engine is not None:
            await self.engine.dispose()
        self.engine = None
        self.session = None
db= Database()
async def get_db():
    if db.session is None:
        raise RuntimeError("db is sleep")
    async with db.session() as session:
        yield session