from datetime import datetime
from pydantic import BaseModel
from app.models.user import Gender


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ProfilePhotoResponse(BaseModel):
    id: int
    file_path: str
    order_index: int

    class Config:
        from_attributes = True


class ProfileResponse(BaseModel):
    id: int
    user_id: int
    display_name: str | None
    bio: str | None
    gender: Gender | None
    birth_date: datetime | None
    city: str | None
    min_age_preference: int | None
    max_age_preference: int | None
    gender_preference: Gender | None
    max_distance_km: int | None
    photos: list[ProfilePhotoResponse] = []

    class Config:
        from_attributes = True


class ProfileUpdate(BaseModel):
    display_name: str | None = None
    bio: str | None = None
    gender: Gender | None = None
    birth_date: datetime | None = None
    latitude: float | None = None
    longitude: float | None = None
    city: str | None = None
    min_age_preference: int | None = None
    max_age_preference: int | None = None
    gender_preference: Gender | None = None
    max_distance_km: int | None = None
