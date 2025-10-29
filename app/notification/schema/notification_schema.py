from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List, Generic, TypeVar


class NotificationCreate(BaseModel):
    """알림 생성 스키마"""
    title: str = Field(..., max_length=255, description="제목")
    content: str = Field(..., description="내용")
    end_date: datetime = Field(..., description="종료일")


class NotificationUpdate(BaseModel):
    """알림 수정 스키마"""
    title: Optional[str] = Field(None, max_length=255, description="제목")
    content: Optional[str] = Field(None, description="내용")
    end_date: Optional[datetime] = Field(None, description="종료일")


class NotificationResponse(BaseModel):
    """알림 응답 스키마"""
    notification_id: int
    writer_id: str
    title: str
    content: str
    is_open: bool
    end_date: datetime
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


T = TypeVar('T')


class PaginatedResponse(BaseModel, Generic[T]):
    """커서 기반 페이지네이션 응답 스키마"""
    has_next: bool = Field(..., description="다음 페이지 존재 여부")
    values: List[T] = Field(..., description="조회된 데이터 리스트")
