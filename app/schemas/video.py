from datetime import datetime
from pydantic import BaseModel


class VideoCreate(BaseModel):
    caption: str | None = None
    duration_seconds: float | None = None


class VideoResponse(BaseModel):
    id: int
    user_id: int
    file_path: str
    thumbnail_path: str | None
    caption: str | None
    duration_seconds: float | None
    view_count: int
    like_count: int = 0
    comment_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    text: str
    parent_id: int | None = None


class CommentResponse(BaseModel):
    id: int
    video_id: int
    user_id: int
    text: str
    parent_id: int | None
    created_at: datetime

    class Config:
        from_attributes = True
