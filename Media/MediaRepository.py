
from sqlalchemy.ext.asyncio import AsyncSession
from  sqlalchemy import select
from .media import Media

class Repository:
    def  __init__(self,db):
        self.db:AsyncSession = db

    async def store(self,file:Media)->Media:
        try:

            self.db.add(file)
            await self.db.commit()
            await self.db.refresh(file)
            return file
        except Exception as e:
            await self.db.rollback()
            raise



    async def delete(self,file:Media)->None:

        try:
            await self.db.delete(file)
            await self.db.commit()
        except Exception as e :
            await self.db.rollback()
            raise

    async def get_by_id(self, media_id: int) -> Media | None:
        return await self.db.get(Media, media_id)

    async def get_file(self,obj_key:str)-> Media | None:

            stmt = select(Media).where(Media.object_key==obj_key)
            result =await  self.db.scalars(stmt)
            return  result.one_or_none()


    async def get_all_file(self,user_id:int):

            stmt = select(Media).where(Media.user_id==user_id).order_by(Media.created_at)
            result=  await self.db.scalars(stmt)
            return  result.all()

