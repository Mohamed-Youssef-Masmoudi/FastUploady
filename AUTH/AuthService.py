from datetime import datetime, timedelta, timezone
from typing import Any, Literal

import jwt
from jwt import PyJWTError

from ..AUTH.AuthSetting import authSetting
from ..Redis.CacheService import CacheService

TokenType = Literal["access", "refresh"]


class AuthService:
    def __init__(self, redis: CacheService):
        self.redis = redis

    @staticmethod
    def _blacklist_key(token: str) -> str:
        return f"blacklist:{token}"

    def Create_Access_Token(self, user_id: int) -> str:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=authSetting.ACCESS_TOKEN_EXPIRE_MINUTES
        )
        payload = {"sub": str(user_id), "exp": expire, "type": "access"}
        return jwt.encode(
            payload,
            authSetting.JWT_ACCESS.get_secret_value(),
            algorithm=authSetting.JWT_ALGORITHM,
        )

    def Create_Refresh_Token(self, user_id: int) -> str:
        expire = datetime.now(timezone.utc) + timedelta(
            days=authSetting.REFRESH_TOKEN_EXPIRE_DAYS
        )
        payload = {"sub": str(user_id), "exp": expire, "type": "refresh"}
        return jwt.encode(
            payload,
            authSetting.JWT_REFRESH.get_secret_value(),
            algorithm=authSetting.JWT_ALGORITHM,
        )

    def return_payload(self, token: str, token_type: TokenType) -> dict[str, Any] | None:
        secret = (
            authSetting.JWT_ACCESS if token_type == "access" else authSetting.JWT_REFRESH
        ).get_secret_value()
        try:
            payload = jwt.decode(
                token,
                secret,
                algorithms=[authSetting.JWT_ALGORITHM],
                options={"require": ["exp", "sub"]},
            )
        except PyJWTError:
            return None
        if payload.get("type") != token_type:
            return None
        return payload

    async def add_BlackList(self, token: str, token_type: TokenType) -> None:
        payload = self.return_payload(token, token_type)
        if payload is None:
            return
        ttl = int(payload["exp"] - datetime.now(timezone.utc).timestamp())
        if ttl > 0:
            await self.redis.set(self._blacklist_key(token), True, ttl)

    async def is_blacklisted(self, token: str) -> bool:
        return await self.redis.exists(self._blacklist_key(token))

    async def get_data(self, token: str, token_type: TokenType) -> int | None:
        payload = self.return_payload(token, token_type)
        if payload is None:
            return None
        if await self.is_blacklisted(token):
            return None
        return int(payload["sub"])