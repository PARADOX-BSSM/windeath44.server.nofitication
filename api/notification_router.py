from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from enum import Enum

from core.db.database import get_db
from core.deps.get_user_id import get_user_id
from core.dto.response import ApiResponse
from app.notification.service.notification_service import NotificationService
from app.notification.schema.notification_schema import (
    NotificationCreate,
    NotificationUpdate,
    NotificationResponse,
    PaginatedResponse
)

router = APIRouter(prefix="/notifications", tags=["notifications"])


async def get_notification_service(db: AsyncSession = Depends(get_db)) -> NotificationService:
    """NotificationService 의존성 주입"""
    return NotificationService(db)


@router.post(
    "/",
    response_model=ApiResponse[None],
    status_code=status.HTTP_201_CREATED,
    summary="알림 생성"
)
async def create_notification(
    data: NotificationCreate,
    writer_id: str = Depends(get_user_id),
    service: NotificationService = Depends(get_notification_service)
):
    """새로운 알림을 생성합니다."""
    await service.create_notification(data, writer_id)
    return ApiResponse.created(message="Notification created successfully")

@router.get(
    "/public",
    response_model=ApiResponse[List[NotificationResponse]],
    summary="공개 알림 목록 조회 (유저용)"
)
async def get_public_notifications(
    skip: int = Query(0, ge=0, description="건너뛸 개수"),
    limit: int = Query(100, ge=1, le=1000, description="조회할 개수"),
    service: NotificationService = Depends(get_notification_service)
):
    """공개된 알림 목록을 조회합니다. (is_open=true인 것만)"""
    notifications = await service.get_public_notifications(skip=skip, limit=limit)
    return ApiResponse.success(message="Public notifications retrieved", data=notifications)

@router.get(
    "/",
    response_model=ApiResponse[List[NotificationResponse]],
    summary="알림 목록 조회"
)
async def get_notifications(
    skip: int = Query(0, ge=0, description="건너뛸 개수"),
    limit: int = Query(100, ge=1, le=1000, description="조회할 개수"),
    service: NotificationService = Depends(get_notification_service)
):
    """모든 알림 목록을 조회합니다."""
    notifications = await service.get_all_notifications(skip=skip, limit=limit)
    return ApiResponse.success(message="Notifications retrieved", data=notifications)

@router.put(
    "/{notification_id}",
    response_model=ApiResponse[None],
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
    return ApiResponse.updated(message="Notification updated successfully")


@router.delete(
    "/{notification_id}",
    response_model=ApiResponse[None],
    status_code=status.HTTP_200_OK,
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
    return ApiResponse.deleted(message="Notification deleted successfully")


class NotificationStatus(str, Enum):
    """알림 상태 필터"""
    OPEN = "open"
    CLOSE = "close"
    ALL = "all"


@router.get(
    "/list",
    response_model=ApiResponse[PaginatedResponse[NotificationResponse]],
    summary="커서 기반 페이지네이션 알림 조회"
)
async def get_notifications_with_cursor(
    status_filter: NotificationStatus = Query(NotificationStatus.ALL, alias="status", description="알림 상태 (open, close, all)"),
    cursor: Optional[int] = Query(None, description="마지막 notification_id (다음 페이지 조회 시 사용)"),
    limit: int = Query(20, ge=1, le=100, description="조회할 개수"),
    service: NotificationService = Depends(get_notification_service)
):
    """커서 기반 페이지네이션으로 알림을 조회합니다.
    
    - status: open (공개된 알림만), close (비공개 알림만), all (전체)
    - cursor: 이전 조회의 마지막 notification_id (없으면 처음부터)
    - limit: 한 번에 조회할 개수 (최대 100)
    
    응답:
    - has_next: 다음 페이지 존재 여부
    - values: 알림 리스트
    """
    paginated_result = await service.get_notifications_with_cursor(
        cursor=cursor,
        limit=limit,
        status=status_filter.value
    )
    return ApiResponse.success(
        message=f"Notifications retrieved with status: {status_filter.value}",
        data=paginated_result
    )

@router.patch(
    "/{notification_id}/open",
    response_model=ApiResponse[None],
    summary="알림 공개 처리 (어드민용)"
)
async def open_notification(
    notification_id: int,
    service: NotificationService = Depends(get_notification_service)
):
    """알림을 공개 상태로 변경합니다. (is_open=true)"""
    notification = await service.toggle_is_open(notification_id, True)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Notification with id {notification_id} not found"
        )
    return ApiResponse.updated(message="Notification opened successfully")


@router.patch(
    "/{notification_id}/close",
    response_model=ApiResponse[None],
    summary="알림 비공개 처리 (어드민용)"
)
async def close_notification(
    notification_id: int,
    service: NotificationService = Depends(get_notification_service)
):
    """알림을 비공개 상태로 변경합니다. (is_open=false)"""
    notification = await service.toggle_is_open(notification_id, False)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Notification with id {notification_id} not found"
        )
    return ApiResponse.updated(message="Notification closed successfully")

