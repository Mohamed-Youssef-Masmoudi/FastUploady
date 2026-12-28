import asyncio
import json
from typing import Callable,TypeVar

T=TypeVar("T")

from redis.asyncio import Redis
class CacheService:
    def __init__(self,redis:Redis,prefix:str="cache"):
        self.redis=redis
        self.prefix=prefix
    def _key(self,key:str)->str:
        return f"{self.prefix}:{key}"

    async def set(self,key,value,ttl:int=300):
        return await self.redis.setex(
            name=self._key(key),
            value=json.dumps(value,default=str),
            time=ttl
        )
    async def get(self,key:str):
       data= await self.redis.get(self._key(key))
       return json.loads(data) if data  is not None else None

    async def exists(self,key:str):
        return await self.redis.exists(self._key(key))>0

    async def deletes(self,pattern:str):
        cursor=0
        count=100
        while True:
            cursor,keys=await self.redis.scan(
               cursor= cursor,
                match=self._key(pattern),
                count=count

            )
            if keys:
                await self.redis.delete(*keys)
            if count==0:
                break




    async def remember(self,key,callback:Callable[[],T],ttl:int=300):
        cached = await self.get(key)
        if cached is not None:
            return cached
        result = await callback() if asyncio.iscoroutinefunction(callback) else callback()
        await self.set(key,result,ttl)
        return result




