from fastapi import FastAPI
from contextlib import asynccontextmanager

from .RustFs.RustfsSetting import settings
from .Redis.CacheService import CacheService
from .Redis.RedisManager import RedisManager
from .DatabaseConfig import db
from .RustFs.Storage import Storage
from .Settings import  appSetting
from .AUTH.AuthService import AuthService
from .Users.UserRoute import user_route
from .Media.MediaRoute import media_route
from fastapi.middleware.cors import CORSMiddleware



@asynccontextmanager
async def lifespan(app:FastAPI):
    await db.connect(str(appSetting.DATABASE_URL))
    redis=RedisManager()
    await redis.connect()
    client = redis.get_client()
    cache =CacheService(client)
    auth_service = AuthService(cache)
    app.state.auth_service=auth_service
    storage = Storage()
    storage.connect()
    storage.createBucket(settings.BUCKET_NAME)
    app.state.storage=storage
    try:
        yield
    finally:
        await db.disconnect()
        await redis.disconnect()
        storage.disconnect()
app = FastAPI(lifespan=lifespan)
app.include_router(media_route)
app.include_router(user_route)
app.add_middleware(
    CORSMiddleware,
        allow_credentials=True,
        allow_origins=appSetting.CORS_ORIGINS,
        allow_headers=appSetting.CORS_HEADERS,
allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],




     )








