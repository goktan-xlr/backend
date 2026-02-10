from datetime import datetime
from pydantic import BaseModel
from app.models.social import SwipeDirection


class SwipeRequest(BaseModel):
    swiped_user_id: int
    direction: SwipeDirection


class SwipeResponse(BaseModel):
    id: int
    swiped_user_id: int
    direction: SwipeDirection
    is_match: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


class MatchResponse(BaseModel):
    id: int
    user1_id: int
    user2_id: int
    created_at: datetime

    class Config:
        from_attributes = True
