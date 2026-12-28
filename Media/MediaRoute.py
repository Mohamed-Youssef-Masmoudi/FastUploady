from fastapi import APIRouter, Depends, File, Response, UploadFile, status

from ..dependencies import get_current_user, get_media_service
from .MedisaService import MediaService
from .MediaSchema import (
    LargeUploadInitIn,
    LargeUploadInitOut,
    MediaOut,
    PresignedUrlOut,
)
from ..Users.users import User

media_route = APIRouter(prefix="/api/media", tags=["Media"])


@media_route.post(
    "/uploadSmall",
    response_model=MediaOut,
    status_code=status.HTTP_201_CREATED,
)
async def upload_small(
    user: User = Depends(get_current_user),
    f: UploadFile = File(...),
    service: MediaService = Depends(get_media_service),
) -> MediaOut:
    try:
        media = await service.upload_file(f.file, user.id)
        return MediaOut.model_validate(media)
    finally:
        await f.close()


@media_route.post(
    "/builtUrl",
    response_model=LargeUploadInitOut,
    status_code=status.HTTP_201_CREATED,
)
async def get_url(
        f: UploadFile = File(...),
    user: User = Depends(get_current_user),
    service: MediaService = Depends(get_media_service),
) -> LargeUploadInitOut:
    data = await service.init_large_upload(
        f.size,
        f.content_type,
        user.id,
    )
    return LargeUploadInitOut(
        upload_url=data["upload_url"],
        object_key=data["key"],
    )


@media_route.post("/uploadLargeUrl", response_model=MediaOut)
async def upload_large(
    key: str,
    service: MediaService = Depends(get_media_service),
    user: User = Depends(get_current_user),
) -> MediaOut:
    media = await service.complete_large_upload(key, user.id)
    return MediaOut.model_validate(media)


@media_route.get("/getfile", response_model=PresignedUrlOut)
async def get_file(
    key: str,
    service: MediaService = Depends(get_media_service),
    user: User = Depends(get_current_user),
) -> PresignedUrlOut:
    url = await service.get_file(key, user.id)
    return PresignedUrlOut(object_key=key, download_url=url)


@media_route.get("", response_model=list[MediaOut])
async def list_files(
    service: MediaService = Depends(get_media_service),
    user: User = Depends(get_current_user),
) -> list[MediaOut]:
    items = await service.get_file_all(user.id)
    return [MediaOut.model_validate(item) for item in items]


@media_route.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file(
    key: str,
    service: MediaService = Depends(get_media_service),
    user: User = Depends(get_current_user),
) -> Response:
    await service.delete_file(key, user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)