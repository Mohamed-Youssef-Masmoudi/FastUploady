from fastapi import Depends, Request, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from .AUTH.AuthService import AuthService
from .DatabaseConfig import get_db
from .Media.MedisaService import MediaService
from .RustFs.Storage import Storage
from .Users.UserRepository import UserRepository
from .Users.UserService import UserService
from .Users.users import User
from .Media.MediaRepository import Repository



def get_auth_service(request: Request) -> AuthService:
    return request.app.state.auth_service

def get_user_repository(
    session: AsyncSession = Depends(get_db),
) -> UserRepository:
    return UserRepository(session)
def get_media_repository(
    session: AsyncSession = Depends(get_db),
) ->Repository :
    return Repository(session)




async def get_user_service(
    user_repository: UserRepository = Depends(get_user_repository),
    auth: AuthService = Depends(get_auth_service),
) -> UserService:
    return UserService(auth, user_repository)

bearer = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    service: UserService = Depends(get_user_service),
) -> User:
    user_id = await service.authservice.get_data(credentials.credentials, "access")
    if user_id is None:
        raise HTTPException(401, "Invalid or expired token")
    return await service.get(user_id)
def get_token(
credentials: HTTPAuthorizationCredentials = Depends(bearer),
):
    return credentials.credentials

def get_storage(request: Request) -> Storage:
    return request.app.state.storage


async def get_media_service(
    media_repository: Repository = Depends(get_media_repository),
    storage: Storage = Depends(get_storage),
) -> MediaService:
    return MediaService(media_repository=media_repository, storage=storage)