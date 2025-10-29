from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class NotificationCreate(BaseModel):
    """알림 생성 스키마"""
    writer_id: str = Field(..., description="작성자 ID")
    title: str = Field(..., max_length=255, description="제목")
    content: str = Field(..., description="내용")


class NotificationUpdate(BaseModel):
    """알림 수정 스키마"""
    title: Optional[str] = Field(None, max_length=255, description="제목")
    content: Optional[str] = Field(None, description="내용")


class NotificationResponse(BaseModel):
    """알림 응답 스키마"""
    notification_id: int
    writer_id: str
    title: str
    content: str
    is_open: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
