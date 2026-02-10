from datetime import datetime
from pydantic import BaseModel


class MessageCreate(BaseModel):
    """Mesaj göndermek için body."""
    receiver_id: int
    text: str


class MessageResponse(BaseModel):
    """Tekil mesaj yanıtı."""
    id: int
    sender_id: int
    receiver_id: int
    text: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ChatSummary(BaseModel):
    """Sohbet listesi öğesi (eşleşme + son mesaj önizlemesi)."""
    match_id: int
    other_user_id: int
    last_message: str | None
    last_message_at: datetime
    unread_count: int
