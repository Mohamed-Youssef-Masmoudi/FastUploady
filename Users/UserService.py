import bcrypt
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool

from ..AUTH.AuthService import AuthService
from .UserRepository import UserRepository
from .users import User

MAX_PASSWORD_BYTES = 72
_DUMMY_HASH = bcrypt.hashpw(b"dummy-password", bcrypt.gensalt()).decode()


class UserService:
    def __init__(self, authservice: AuthService, userrepository: UserRepository):
        self.authservice = authservice
        self.userrepository = userrepository

    @staticmethod
    def _hash_password(password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    @staticmethod
    def _verify_password(password: str, password_hash: str) -> bool:
        try:
            return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
        except ValueError:
            return False

    @staticmethod
    def _check_password_rules(password: str) -> None:
        if len(password) < 8:
            raise HTTPException(400, "Password must be at least 8 characters")
        if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
            raise HTTPException(400, "Password is too long")

    async def get(self, user_id: int) -> User:
        user = await self.userrepository.get_by_id(user_id)
        if user is None:
            raise HTTPException(404, "User not found")
        return user

    async def register(self, email: str, username: str, password: str) -> User:
        self._check_password_rules(password)
        user = User(
            email=email.strip().lower(),
            username=username.strip(),
            password_hash=await run_in_threadpool(self._hash_password, password),
        )
        try:
            return await self.userrepository.add(user)
        except IntegrityError:
            raise HTTPException(409, "Email or username already exists")

    async def login(self, email: str, password: str) -> dict[str, str]:
        user = await self.userrepository.get_by_email(email)

        hash_to_check = user.password_hash if user else _DUMMY_HASH
        valid = await run_in_threadpool(self._verify_password, password, hash_to_check)

        if user is None or not valid:
            raise HTTPException(401, "Invalid email or password")

        return self._new_tokens(user.id)

    async def refresh(self, refresh_token: str) -> dict[str, str]:
        user_id = await self.authservice.get_data(refresh_token, "refresh")
        if user_id is None:
            raise HTTPException(401, "Invalid or expired refresh token")

        user = await self.userrepository.get_by_id(user_id)
        if user is None:
            raise HTTPException(401, "User no longer exists")

        await self.authservice.add_BlackList(refresh_token, "refresh")
        return self._new_tokens(user.id)

    async def logout(self, access_token: str, refresh_token: str | None = None) -> None:
        await self.authservice.add_BlackList(access_token, "access")
        if refresh_token:
            await self.authservice.add_BlackList(refresh_token, "refresh")

    def _new_tokens(self, user_id: int) -> dict[str, str]:
        return {
            "access_token": self.authservice.Create_Access_Token(user_id),
            "refresh_token": self.authservice.Create_Refresh_Token(user_id),
            "token_type": "bearer",
        }