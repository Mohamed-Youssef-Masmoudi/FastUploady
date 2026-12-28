from fastapi import APIRouter, Depends

from ..dependencies import get_current_user, get_token, get_user_service
from .UserSchema import LoginIn, RefreshIn, RegisterIn, TokenOut, UserOut
from .users import User
from .UserService import UserService

user_route = APIRouter(prefix="/api/users", tags=["users"])


@user_route.post("/register", response_model=UserOut, status_code=201)
async def register(body: RegisterIn, service: UserService = Depends(get_user_service)):
    return await service.register(body.email, body.username, body.password)


@user_route.post("/login", response_model=TokenOut)
async def login(body: LoginIn, service: UserService = Depends(get_user_service)):
    return await service.login(body.email, body.password)


@user_route.post("/refresh", response_model=TokenOut)
async def refresh(body: RefreshIn, service: UserService = Depends(get_user_service)):
    return await service.refresh(body.refresh_token)


@user_route.get("/me", response_model=UserOut)
async def get_me(user: User = Depends(get_current_user)):
    return user


@user_route.post("/logout", status_code=204)
async def logout(
    body: RefreshIn,
    access_token: str = Depends(get_token),
    user: User = Depends(get_current_user),          # makes sure the access token is valid
    service: UserService = Depends(get_user_service),
):
    await service.logout(access_token, body.refresh_token)