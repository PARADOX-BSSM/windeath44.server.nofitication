from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from core.database import get_db
from app.notification.service.notification_service import NotificationService
from app.notification.schema.notification_schema import (
    NotificationCreate,
    NotificationUpdate,
    NotificationResponse
)

router = APIRouter(prefix="/notifications", tags=["notifications"])


async def get_notification_service(db: AsyncSession = Depends(get_db)) -> NotificationService:
    """NotificationService 의존성 주입"""
    return NotificationService(db)


@router.post(
    "/",
    response_model=NotificationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="알림 생성"
)
async def create_notification(
    data: NotificationCreate,
    service: NotificationService = Depends(get_notification_service)
):
    """새로운 알림을 생성합니다."""
    return await service.create_notification(data)


@router.get(
    "/{notification_id}",
    response_model=NotificationResponse,
    summary="알림 조회"
)
async def get_notification(
    notification_id: int,
    service: NotificationService = Depends(get_notification_service)
):
    """ID로 알림을 조회합니다."""
    notification = await service.get_notification(notification_id)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Notification with id {notification_id} not found"
        )
    return notification


@router.get(
    "/",
    response_model=List[NotificationResponse],
    summary="알림 목록 조회"
)
async def get_notifications(
    skip: int = Query(0, ge=0, description="건너뛸 개수"),
    limit: int = Query(100, ge=1, le=1000, description="조회할 개수"),
    service: NotificationService = Depends(get_notification_service)
):
    """모든 알림 목록을 조회합니다."""
    return await service.get_all_notifications(skip=skip, limit=limit)

@router.put(
    "/{notification_id}",
    response_model=NotificationResponse,
    summary="알림 수정"
)
async def update_notification(
    notification_id: int,
    data: NotificationUpdate,
    service: NotificationService = Depends(get_notification_service)
):
    """알림을 수정합니다."""
    notification = await service.update_notification(notification_id, data)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Notification with id {notification_id} not found"
        )
    return notification


@router.delete(
    "/{notification_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="알림 삭제"
)
async def delete_notification(
    notification_id: int,
    service: NotificationService = Depends(get_notification_service)
):
    """알림을 삭제합니다."""
    success = await service.delete_notification(notification_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Notification with id {notification_id} not found"
        )
    return None


@router.patch(
    "/{notification_id}/open",
    response_model=NotificationResponse,
    summary="알림 읽음 처리"
)
async def open_notification(
    notification_id: int,
    service: NotificationService = Depends(get_notification_service)
):
    """알림을 읽음 상태로 변경합니다."""
    notification = await service.toggle_is_open(notification_id, True)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Notification with id {notification_id} not found"
        )
    return notification


@router.patch(
    "/{notification_id}/close",
    response_model=NotificationResponse,
    summary="알림 읽지 않음 처리"
)
async def close_notification(
    notification_id: int,
    service: NotificationService = Depends(get_notification_service)
):
    """알림을 읽지 않음 상태로 변경합니다."""
    notification = await service.toggle_is_open(notification_id, False)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Notification with id {notification_id} not found"
        )
    return notification


@router.get(
    "/stats/count",
    response_model=dict,
    summary="알림 통계"
)
async def get_notification_stats(
    writer_id: str = Query(None, description="특정 작성자 ID (선택사항)"),
    service: NotificationService = Depends(get_notification_service)
):
    """알림 개수 통계를 조회합니다."""
    if writer_id:
        count = await service.get_writer_count(writer_id)
        return {"writer_id": writer_id, "count": count}
    else:
        count = await service.get_total_count()
        return {"total_count": count}
