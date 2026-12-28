from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from .users import User


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: int) -> User | None:
        return await self.db.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email.strip().lower())
        result = await self.db.scalars(stmt)
        return result.one_or_none()

    async def add(self, user: User) -> User:
        try:
            self.db.add(user)
            await self.db.commit()
            await self.db.refresh(user)
            return user
        except IntegrityError:               # duplicate email or username
            await self.db.rollback()
            raise
        except Exception:
            await self.db.rollback()
            raise

    async def update(self, user: User) -> User:
        try:
            await self.db.commit()           # the session already tracks the changes
            await self.db.refresh(user)
            return user
        except Exception:
            await self.db.rollback()
            raise

    async def delete(self, user: User) -> None:
        try:
            await self.db.delete(user)
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise