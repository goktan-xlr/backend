from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_

from app.database import get_db
from app.models.user import User
from app.models.social import Match
from app.models.message import Message
from app.schemas.message import MessageCreate, MessageResponse, ChatSummary
from app.api.deps import get_current_user

router = APIRouter()


async def _is_match(db: AsyncSession, user1_id: int, user2_id: int) -> bool:
    u1, u2 = min(user1_id, user2_id), max(user1_id, user2_id)
    r = await db.execute(select(Match).where(Match.user1_id == u1, Match.user2_id == u2))
    return r.scalar_one_or_none() is not None


@router.post("/", response_model=MessageResponse)
async def send_message(
    data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Sadece eşleştiğiniz kullanıcıya mesaj gönderin (Tinder)."""
    if data.receiver_id == current_user.id:
        raise HTTPException(status_code=400, detail="Kendinize mesaj gönderemezsiniz")
    if not await _is_match(db, current_user.id, data.receiver_id):
        raise HTTPException(status_code=403, detail="Bu kullanıcı ile eşleşmediniz")
    msg = Message(sender_id=current_user.id, receiver_id=data.receiver_id, text=data.text)
    db.add(msg)
    await db.commit()
    await db.refresh(msg)
    return msg


@router.get("/with/{user_id}", response_model=list[MessageResponse])
async def get_conversation(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Eşleştiğiniz biriyle sohbet geçmişi."""
    if not await _is_match(db, current_user.id, user_id):
        raise HTTPException(status_code=403, detail="Bu kullanıcı ile eşleşmediniz")
    r = await db.execute(
        select(Message)
        .where(
            or_(
                and_(Message.sender_id == current_user.id, Message.receiver_id == user_id),
                and_(Message.sender_id == user_id, Message.receiver_id == current_user.id),
            )
        )
        .order_by(Message.created_at.asc())
        .offset(skip)
        .limit(limit)
    )
    messages = list(r.scalars().all())
    # Okunmamış mesajları işaretle (receiver benim)
    for m in messages:
        if m.receiver_id == current_user.id and not m.is_read:
            m.is_read = True
    await db.commit()
    return messages


@router.get("/chats", response_model=list[ChatSummary])
async def list_chats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Tüm eşleşme sohbetleri listesi (son mesaj önizlemesi ve okunmamış sayısı)."""
    r = await db.execute(
        select(Match).where(or_(Match.user1_id == current_user.id, Match.user2_id == current_user.id))
    )
    matches = r.scalars().all()
    chats = []
    for m in matches:
        other_id = m.user2_id if m.user1_id == current_user.id else m.user1_id
        last = await db.execute(
            select(Message)
            .where(
                or_(
                    and_(Message.sender_id == current_user.id, Message.receiver_id == other_id),
                    and_(Message.sender_id == other_id, Message.receiver_id == current_user.id),
                )
            )
            .order_by(Message.created_at.desc())
            .limit(1)
        )
        last_msg = last.scalar_one_or_none()
        chats.append(
            ChatSummary(
                match_id=m.id,
                other_user_id=other_id,
                last_message=last_msg.text if last_msg else None,
                last_message_at=last_msg.created_at if last_msg else m.created_at,
                unread_count=await _unread_count(db, current_user.id, other_id),
            )
        )
    return sorted(chats, key=lambda x: x.last_message_at, reverse=True)


async def _unread_count(db: AsyncSession, my_id: int, other_id: int) -> int:
    from sqlalchemy import func
    r = await db.execute(
        select(func.count()).select_from(Message).where(
            Message.sender_id == other_id,
            Message.receiver_id == my_id,
            Message.is_read == False,
        )
    )
    return r.scalar() or 0
