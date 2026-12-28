# Redis/RedisSetting.py
from pydantic import RedisDsn
from pydantic_settings import BaseSettings, SettingsConfigDict
from  ..envpath import get_env



class RedisSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=get_env(__file__), extra="ignore")

    REDIS_URL_CACHE: RedisDsn
    REDIS_URL_TASK: RedisDsn
    REDIS_URL_RATELIMIT: RedisDsn


redis_settings = RedisSettings()