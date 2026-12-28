import uuid
from typing import BinaryIO

import magic
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from .media import Media
from .MediaRepository import Repository as MediaRepository
from ..RustFs.RustfsSetting import settings
from ..RustFs.Storage import Storage

MB = 1024 * 1024
MAX_SIZE = 500 * MB
MAX_VIDEO = 2000 * MB
ALLOWED = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "application/pdf": ".pdf",
    "video/mp4": ".mp4",
}


class MediaService:
    def __init__(self, storage: Storage,media_repository:MediaRepository):
        self.storage = storage
        self.repo = media_repository
        self.bucket = settings.BUCKET_NAME

    def _check_file(self, f: BinaryIO) -> tuple[str, int]:
        f.seek(0, 2)
        size = f.tell()
        f.seek(0)
        if size == 0:
            raise HTTPException(400, "File is empty")
        if size > MAX_SIZE:
            raise HTTPException(413, "File too large, use the large upload")
        head = f.read(2048)
        f.seek(0)
        real_type = magic.from_buffer(head, mime=True)
        if real_type not in ALLOWED:
            raise HTTPException(415, f"Unsupported file type: {real_type}")
        return real_type, size

    # ---------- small files: through the server ----------
    async def upload_file(self, f: BinaryIO, user_id: int) -> Media:
        real_type, size = self._check_file(f)
        key = f"{uuid.uuid4()}{ALLOWED[real_type]}"

        await run_in_threadpool(self.storage.UploadMedia, f, self.bucket, key, real_type)

        media = Media(
            bucket_name=self.bucket, object_key=key, file_size=size,
            content_type=real_type, status="ready", user_id=user_id,
        )
        try:
            return await self.repo.store(media)
        except Exception:
            await run_in_threadpool(self.storage.deleteMedia, self.bucket, key)
            raise

    # ---------- large videos: presigned URL ----------
    async def init_large_upload(self, size: int, content_type: str, user_id: int) -> dict:
        if content_type != "video/mp4":
            raise HTTPException(415, "Only mp4 for large uploads")
        if size <= 0 or size > MAX_VIDEO:
            raise HTTPException(413, "Invalid size")

        key = f"{uuid.uuid4()}.mp4"
        media = Media(
            bucket_name=self.bucket, object_key=key, file_size=size,
            content_type=content_type, status="uploading", user_id=user_id,
        )
        await self.repo.store(media)
        url = self.storage.presigned_URL_PUT(self.bucket, key, content_type)
        return {"upload_url": url, "key": key}

    async def complete_large_upload(self, key: str, user_id: int) -> Media:
        media = await self.repo.get_file(key)
        if media is None or media.user_id != user_id:
            raise HTTPException(404, "File not found")

        try:
            info = await run_in_threadpool(self.storage.head_media, self.bucket, key)
        except Exception:
            raise HTTPException(400, "File was not uploaded")

        head = await run_in_threadpool(self.storage.read_first_bytes, self.bucket, key)
        real_type = magic.from_buffer(head, mime=True)

        if real_type != "video/mp4" or info["ContentLength"] > MAX_VIDEO:
            await run_in_threadpool(self.storage.deleteMedia, self.bucket, key)
            await self.repo.delete(media)
            raise HTTPException(415, "Invalid file")

        media.file_size = info["ContentLength"]
        media.status = "ready"
        return await self.repo.store(media)

    # ---------- common ----------
    async def get_file(self, key: str, user_id: int) -> str:
        media = await self.repo.get_file(key)
        if media is None or media.user_id != user_id:
            raise HTTPException(404, "File not found")
        return self.storage.presigned_URL_GET(self.bucket, key)

    async def get_file_all(self, user_id: int) -> list[Media]:
        return await self.repo.get_all_file(user_id)

    async def delete_file(self, key: str, user_id: int) -> None:
        media = await self.repo.get_file(key)
        if media is None or media.user_id != user_id:
            raise HTTPException(404, "File not found")
        await run_in_threadpool(self.storage.deleteMedia, self.bucket, key)
        await self.repo.delete(media)