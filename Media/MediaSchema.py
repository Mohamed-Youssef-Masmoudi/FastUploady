from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class LargeUploadInitIn(BaseModel):
    file_size: int = Field(..., gt=0, description="Total size in bytes")
    content_type: str = Field(..., examples=["video/mp4"])


class LargeUploadCompleteIn(BaseModel):
    object_key: str = Field(..., min_length=1)


class LargeUploadInitOut(BaseModel):
    upload_url: str
    object_key: str


class PresignedUrlOut(BaseModel):
    object_key: str
    download_url: str
    expires_in: int = 300


class MediaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    bucket_name: str
    object_key: str
    file_size: int
    content_type: str
    status: str
    user_id: int
    created_at: datetime