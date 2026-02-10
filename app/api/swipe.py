from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_

from app.database import get_db
from app.models.user import User, UserProfile, ProfilePhoto
from app.models.social import Swipe, SwipeDirection, Match
from app.schemas.swipe import SwipeRequest, SwipeResponse, MatchResponse
from app.schemas.user import ProfileResponse, ProfilePhotoResponse
from app.api.deps import get_current_user
from app.config import get_settings

router = APIRouter()
settings = get_settings()


@router.post("/", response_model=SwipeResponse)
async def swipe_user(
    data: SwipeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Kullanıcıya sağ (like) veya sol (pass) kaydır (Tinder). Sağ + karşı da sağlamışsa match oluşur."""
    if data.swiped_user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Kendinize swipe atamazsınız")
    r = await db.execute(select(User).where(User.id == data.swiped_user_id))
    if not r.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    # Aynı swipe tekrar atılamaz
    r2 = await db.execute(
        select(Swipe).where(Swipe.swiper_id == current_user.id, Swipe.swiped_id == data.swiped_user_id)
    )
    if r2.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Bu kullanıcıya zaten swipe attınız")
    swipe = Swipe(swiper_id=current_user.id, swiped_id=data.swiped_user_id, direction=data.direction)
    db.add(swipe)
    await db.flush()
    is_match = False
    if data.direction == SwipeDirection.right:
        # Karşı taraf da bize right atmış mı?
        r3 = await db.execute(
            select(Swipe).where(
                Swipe.swiper_id == data.swiped_user_id,
                Swipe.swiped_id == current_user.id,
                Swipe.direction == SwipeDirection.right,
            )
        )
        if r3.scalar_one_or_none():
            is_match = True
            u1, u2 = min(current_user.id, data.swiped_user_id), max(current_user.id, data.swiped_user_id)
            existing = await db.execute(select(Match).where(Match.user1_id == u1, Match.user2_id == u2))
            if not existing.scalar_one_or_none():
                db.add(Match(user1_id=u1, user2_id=u2))
    await db.commit()
    await db.refresh(swipe)
    return SwipeResponse(
        id=swipe.id,
        swiped_user_id=swipe.swiped_id,
        direction=swipe.direction,
        is_match=is_match,
        created_at=swipe.created_at,
    )


@router.get("/matches", response_model=list[MatchResponse])
async def list_matches(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Eşleşme listesi (Tinder)."""
    r = await db.execute(
        select(Match)
        .where(or_(Match.user1_id == current_user.id, Match.user2_id == current_user.id))
        .order_by(Match.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(r.scalars().all())


@router.get("/discover", response_model=list[ProfileResponse])
async def discover_users(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Keşfet: Henüz swipe atmadığınız ve sizin de size atmamış kullanıcılar (Tinder kartları)."""
    # Swipe attığımız veya bize swipe atan kullanıcıları çıkar
    subq_swiped = select(Swipe.swiped_id).where(Swipe.swiper_id == current_user.id)
    subq_swipers = select(Swipe.swiper_id).where(Swipe.swiped_id == current_user.id)
    r = await db.execute(
        select(UserProfile)
        .where(UserProfile.user_id != current_user.id)
        .where(UserProfile.user_id.not_in(subq_swiped))
        .where(UserProfile.user_id.not_in(subq_swipers))
        .offset(skip)
        .limit(limit)
    )
    profiles = r.scalars().all()
    out = []
    for p in profiles:
        r2 = await db.execute(
            select(ProfilePhoto).where(ProfilePhoto.user_id == p.user_id).order_by(ProfilePhoto.order_index)
        )
        photos_list = r2.scalars().all()
        photos = [
            ProfilePhotoResponse(id=x.id, file_path=f"/uploads/{x.file_path}", order_index=x.order_index)
            for x in photos_list
        ]
        out.append(
            ProfileResponse(
                id=p.id,
                user_id=p.user_id,
                display_name=p.display_name,
                bio=p.bio,
                gender=p.gender,
                birth_date=p.birth_date,
                city=p.city,
                min_age_preference=p.min_age_preference,
                max_age_preference=p.max_age_preference,
                gender_preference=p.gender_preference,
                max_distance_km=p.max_distance_km,
                photos=photos,
            )
        )
    return out
