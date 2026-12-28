# Redis/RedisManager.py
import queue

from redis.asyncio import BlockingConnectionPool, Redis
from redis.asyncio.retry import Retry
from redis.backoff import ExponentialWithJitterBackoff

from ..Redis.RedisSettings import redis_settings


class RedisManager:
    def __init__(self):
        self.redis: Redis | None = None
        self.pool: BlockingConnectionPool | None = None

    async def connect(self):
        self.pool = BlockingConnectionPool.from_url(
            str(redis_settings.REDIS_URL_CACHE),
            timeout=10,
            queue_class=queue.LifoQueue,
            socket_connect_timeout=2,
            socket_timeout=3,
            socket_keepalive=True,
            decode_responses=True,
            retry=Retry(ExponentialWithJitterBackoff(), 3),
        )
        self.redis = Redis(connection_pool=self.pool)

    async def disconnect(self):
        if self.redis:
            await self.redis.aclose()
        if self.pool:
            await self.pool.disconnect()
        self.redis = None
        self.pool = None

    def get_client(self) -> Redis:
        if self.redis is None:
            raise RuntimeError("Call connect() first")
        return self.redis