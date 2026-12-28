import hashlib
import json
from functools import wraps
def cached(
        key:str,
        ttl:int=300
):
    def decorators(func):
        @wraps(func)
        async def wrap(*args,**kwargs):
            cache = kwargs.get("cache") or getattr(args[0], "cache", None)
            if cache is None:
                 raise RuntimeError("CacheService instance is required")
            key_data = json.dumps({"args": args[1:], "kwargs": kwargs}, default=str)

            keyhash = hashlib.md5(key_data.encode()).hexdigest()
            cache_key = f"{key}:{keyhash}"

            async def load():
                return await func(*args,**kwargs)
            return await cache.remember(cache_key,load,ttl)
        return wrap
    return decorators
