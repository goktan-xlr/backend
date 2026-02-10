from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from app.database import get_db
from app.models.user import User
from app.models.video import Video, VideoLike, VideoComment
from app.models.social import Follow
from app.schemas.video import VideoResponse
from app.api.deps import get_current_user
from app.config import get_settings

router = APIRouter()
settings = get_settings()


def _video_url(path: str | None) -> str | None:
    if not path:
        return None
    return f"/uploads/{path}"


@router.get("/videos", response_model=list[VideoResponse])
async def feed_videos(
    skip: int = 0,
    limit: int = 20,
    feed_type: str = "for_you",  # "for_you" | "following"
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Video akışı (TikTok tarzı).
    - for_you: Algoritmik feed (popüler + yeni)
    - following: Takip ettiğiniz kullanıcıların videoları
    """
    if feed_type == "following":
        subq = select(Follow.following_id).where(Follow.follower_id == current_user.id)
        q = select(Video).where(Video.user_id.in_(subq)).order_by(desc(Video.created_at))
    else:
        # For you: like sayısı + son yüklenenler
        q = (
            select(Video)
            .order_by(desc(Video.created_at))
        )
    r = await db.execute(q.offset(skip).limit(limit))
    videos = r.scalars().all()
    result = []
    for v in videos:
        lc = await db.execute(select(func.count()).select_from(VideoLike).where(VideoLike.video_id == v.id))
        cc = await db.execute(select(func.count()).select_from(VideoComment).where(VideoComment.video_id == v.id))
        result.append(
            VideoResponse(
                id=v.id,
                user_id=v.user_id,
                file_path=_video_url(v.file_path) or v.file_path,
                thumbnail_path=_video_url(v.thumbnail_path) if v.thumbnail_path else None,
                caption=v.caption,
                duration_seconds=v.duration_seconds,
                view_count=v.view_count,
                like_count=lc.scalar() or 0,
                comment_count=cc.scalar() or 0,
                created_at=v.created_at,
            )
        )
    return result


@router.post("/follow/{user_id}")
async def follow_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Kullanıcıyı takip et (TikTok)."""
    if user_id == current_user.id:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Kendinizi takip edemezsiniz")
    from sqlalchemy import and_
    r = await db.execute(select(Follow).where(Follow.follower_id == current_user.id, Follow.following_id == user_id))
    if r.scalar_one_or_none():
        return {"following": True, "message": "Zaten takip ediyorsunuz"}
    db.add(Follow(follower_id=current_user.id, following_id=user_id))
    await db.commit()
    return {"following": True, "message": "Takip edildi"}


@router.delete("/follow/{user_id}")
async def unfollow_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Takibi bırak."""
    from sqlalchemy import delete
    await db.execute(delete(Follow).where(Follow.follower_id == current_user.id, Follow.following_id == user_id))
    await db.commit()
    return {"following": False, "message": "Takipten çıkıldı"}
