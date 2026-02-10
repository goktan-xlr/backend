from pathlib import Path
import uuid
import aiofiles

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete

from app.database import get_db
from app.models.user import User
from app.models.video import Video, VideoLike, VideoComment
from app.schemas.video import VideoResponse, CommentCreate, CommentResponse
from app.api.deps import get_current_user
from app.config import get_settings

router = APIRouter()
settings = get_settings()


def _allowed_video(filename: str) -> bool:
    return any(filename.lower().endswith(ext) for ext in settings.allowed_video_extensions)


def _video_url(path: str | None) -> str | None:
    if not path:
        return None
    return f"/uploads/{path}"


@router.get("", response_model=list[VideoResponse])
async def list_videos(
    user_id: int | None = None,
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Video listesi. user_id verilmezse tüm videolar (feed benzeri), verilirse o kullanıcının videoları."""
    q = select(Video).order_by(Video.created_at.desc())
    if user_id is not None:
        q = q.where(Video.user_id == user_id)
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


@router.post("/upload", response_model=VideoResponse)
async def upload_video(
    file: UploadFile = File(...),
    caption: str | None = Form(None),
    duration_seconds: float | None = Form(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Video yükle (TikTok tarzı)."""
    if not _allowed_video(file.filename or ""):
        raise HTTPException(
            status_code=400,
            detail=f"İzin verilen formatlar: {', '.join(settings.allowed_video_extensions)}",
        )
    path = Path(settings.upload_dir) / "videos" / f"{current_user.id}_{uuid.uuid4().hex}{Path(file.filename or '').suffix}"
    path.parent.mkdir(parents=True, exist_ok=True)
    async with aiofiles.open(path, "wb") as f:
        content = await file.read()
        if len(content) > settings.max_upload_size_mb * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Dosya boyutu çok büyük")
        await f.write(content)
    relative = f"videos/{path.name}"
    video = Video(
        user_id=current_user.id,
        file_path=relative,
        caption=caption,
        duration_seconds=duration_seconds,
    )
    db.add(video)
    await db.commit()
    await db.refresh(video)
    return VideoResponse(
        id=video.id,
        user_id=video.user_id,
        file_path=_video_url(relative) or relative,
        thumbnail_path=video.thumbnail_path,
        caption=video.caption,
        duration_seconds=video.duration_seconds,
        view_count=video.view_count,
        like_count=0,
        comment_count=0,
        created_at=video.created_at,
    )


@router.post("/{video_id}/thumbnail", response_model=VideoResponse)
async def upload_video_thumbnail(
    video_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Videoya kapak görseli (thumbnail) yükle. Opsiyonel; yoksa oynatıcı kendi gösterir."""
    allowed = lambda fn: any(fn.lower().endswith(e) for e in settings.allowed_image_extensions)
    if not file.filename or not allowed(file.filename):
        raise HTTPException(status_code=400, detail="Sadece resim (jpg, png, webp) yükleyebilirsiniz.")
    r = await db.execute(select(Video).where(Video.id == video_id))
    video = r.scalar_one_or_none()
    if not video or video.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Video bulunamadı veya yetkiniz yok.")
    ext = Path(file.filename or "img").suffix.lower()
    thumb_path = Path(settings.upload_dir) / "thumbnails" / f"v{video_id}_{uuid.uuid4().hex}{ext}"
    thumb_path.parent.mkdir(parents=True, exist_ok=True)
    async with aiofiles.open(thumb_path, "wb") as f:
        content = await file.read()
        if len(content) > settings.max_upload_size_mb * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Dosya boyutu çok büyük")
        await f.write(content)
    video.thumbnail_path = f"thumbnails/{thumb_path.name}"
    await db.commit()
    await db.refresh(video)
    lc = await db.execute(select(func.count()).select_from(VideoLike).where(VideoLike.video_id == video_id))
    cc = await db.execute(select(func.count()).select_from(VideoComment).where(VideoComment.video_id == video_id))
    return VideoResponse(
        id=video.id,
        user_id=video.user_id,
        file_path=_video_url(video.file_path) or video.file_path,
        thumbnail_path=_video_url(video.thumbnail_path),
        caption=video.caption,
        duration_seconds=video.duration_seconds,
        view_count=video.view_count,
        like_count=lc.scalar() or 0,
        comment_count=cc.scalar() or 0,
        created_at=video.created_at,
    )


@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(
    video_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Video detayı. Görüntülenme sayısı artar."""
    r = await db.execute(select(Video).where(Video.id == video_id))
    video = r.scalar_one_or_none()
    if not video:
        raise HTTPException(status_code=404, detail="Video bulunamadı")
    video.view_count += 1
    await db.commit()
    lc = await db.execute(select(func.count()).select_from(VideoLike).where(VideoLike.video_id == video_id))
    cc = await db.execute(select(func.count()).select_from(VideoComment).where(VideoComment.video_id == video_id))
    return VideoResponse(
        id=video.id,
        user_id=video.user_id,
        file_path=_video_url(video.file_path) or video.file_path,
        thumbnail_path=_video_url(video.thumbnail_path) if video.thumbnail_path else None,
        caption=video.caption,
        duration_seconds=video.duration_seconds,
        view_count=video.view_count,
        like_count=lc.scalar() or 0,
        comment_count=cc.scalar() or 0,
        created_at=video.created_at,
    )


@router.post("/{video_id}/like")
async def like_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Videoyu beğen (TikTok)."""
    r = await db.execute(select(Video).where(Video.id == video_id))
    if not r.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Video bulunamadı")
    r2 = await db.execute(select(VideoLike).where(VideoLike.video_id == video_id, VideoLike.user_id == current_user.id))
    if r2.scalar_one_or_none():
        await db.execute(delete(VideoLike).where(VideoLike.video_id == video_id, VideoLike.user_id == current_user.id))
        await db.commit()
        return {"liked": False, "message": "Beğeni kaldırıldı"}
    db.add(VideoLike(video_id=video_id, user_id=current_user.id))
    await db.commit()
    return {"liked": True, "message": "Beğenildi"}


@router.post("/{video_id}/comments", response_model=CommentResponse)
async def add_comment(
    video_id: int,
    data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Videoya yorum yap (TikTok)."""
    r = await db.execute(select(Video).where(Video.id == video_id))
    if not r.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Video bulunamadı")
    comment = VideoComment(video_id=video_id, user_id=current_user.id, text=data.text, parent_id=data.parent_id)
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    return comment


@router.get("/{video_id}/comments", response_model=list[CommentResponse])
async def list_comments(
    video_id: int,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Videonun yorumları."""
    r = await db.execute(
        select(VideoComment).where(VideoComment.video_id == video_id).order_by(VideoComment.created_at.desc()).offset(skip).limit(limit)
    )
    return list(r.scalars().all())
