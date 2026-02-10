from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pathlib import Path
import uuid
import aiofiles

from app.database import get_db
from app.models.user import User, UserProfile, ProfilePhoto
from app.schemas.user import UserResponse, ProfileResponse, ProfileUpdate, ProfilePhotoResponse
from app.api.deps import get_current_user
from app.config import get_settings

router = APIRouter()
settings = get_settings()


def _allowed_image(filename: str) -> bool:
    return any(filename.lower().endswith(ext) for ext in settings.allowed_image_extensions)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Giriş yapmış kullanıcı bilgisi."""
    return current_user


@router.get("/me/profile", response_model=ProfileResponse)
async def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Kendi profil detayı (Tinder tarzı tercihler dahil)."""
    r = await db.execute(select(UserProfile).where(UserProfile.user_id == current_user.id))
    profile = r.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Profil bulunamadı")
    r2 = await db.execute(
        select(ProfilePhoto).where(ProfilePhoto.user_id == current_user.id).order_by(ProfilePhoto.order_index)
    )
    photos = r2.scalars().all()
    return _profile_to_response(profile, photos)


@router.patch("/me/profile", response_model=ProfileResponse)
async def update_my_profile(
    data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Profil güncelle (bio, tercihler, konum vb.)."""
    r = await db.execute(select(UserProfile).where(UserProfile.user_id == current_user.id))
    profile = r.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Profil bulunamadı")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(profile, k, v)
    await db.commit()
    await db.refresh(profile)
    r2 = await db.execute(
        select(ProfilePhoto).where(ProfilePhoto.user_id == current_user.id).order_by(ProfilePhoto.order_index)
    )
    photos = r2.scalars().all()
    return _profile_to_response(profile, photos)


@router.post("/me/photos", response_model=ProfilePhotoResponse)
async def upload_profile_photo(
    file: UploadFile = File(...),
    order_index: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Profil fotoğrafı yükle (Tinder tarzı galeri)."""
    if not _allowed_image(file.filename or ""):
        raise HTTPException(
            status_code=400,
            detail=f"İzin verilen formatlar: {', '.join(settings.allowed_image_extensions)}",
        )
    ext = Path(file.filename or "img").suffix.lower()
    path = Path(settings.upload_dir) / "photos" / f"{current_user.id}_{uuid.uuid4().hex}{ext}"
    path.parent.mkdir(parents=True, exist_ok=True)
    async with aiofiles.open(path, "wb") as f:
        content = await file.read()
        if len(content) > settings.max_upload_size_mb * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Dosya boyutu çok büyük")
        await f.write(content)
    relative = f"photos/{path.name}"
    photo = ProfilePhoto(user_id=current_user.id, file_path=relative, order_index=order_index)
    db.add(photo)
    await db.commit()
    await db.refresh(photo)
    return ProfilePhotoResponse(
        id=photo.id,
        file_path=f"/uploads/{relative}",
        order_index=photo.order_index,
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Kullanıcı bilgisi (public)."""
    r = await db.execute(select(User).where(User.id == user_id))
    user = r.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    return user


@router.get("/{user_id}/profile", response_model=ProfileResponse)
async def get_user_profile(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Başka bir kullanıcının profili (keşfet/swipe için)."""
    r = await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
    profile = r.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Profil bulunamadı")
    r2 = await db.execute(
        select(ProfilePhoto).where(ProfilePhoto.user_id == user_id).order_by(ProfilePhoto.order_index)
    )
    photos = r2.scalars().all()
    return _profile_to_response(profile, photos, base_url="/uploads/")


def _profile_to_response(profile, photos, base_url: str = "/uploads/"):
    return ProfileResponse(
        id=profile.id,
        user_id=profile.user_id,
        display_name=profile.display_name,
        bio=profile.bio,
        gender=profile.gender,
        birth_date=profile.birth_date,
        city=profile.city,
        min_age_preference=profile.min_age_preference,
        max_age_preference=profile.max_age_preference,
        gender_preference=profile.gender_preference,
        max_distance_km=profile.max_distance_km,
        photos=[
            ProfilePhotoResponse(id=p.id, file_path=f"{base_url}{p.file_path}", order_index=p.order_index)
            for p in photos
        ],
    )
