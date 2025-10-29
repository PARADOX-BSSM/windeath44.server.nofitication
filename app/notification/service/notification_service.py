from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.notification.repository.notification_repository import NotificationRepository
from app.notification.schema.notification_schema import (
    NotificationCreate,
    NotificationUpdate,
    NotificationResponse,
    PaginatedResponse
)


class NotificationService:
    """Notification 비동기 비즈니스 로직 레이어"""

    def __init__(self, db: AsyncSession):
        self.repository = NotificationRepository(db)

    async def create_notification(self, data: NotificationCreate, writer_id: str) -> NotificationResponse:
        """알림 생성"""
        notification = await self.repository.create(
            writer_id=writer_id,
            title=data.title,
            content=data.content,
            end_date=data.end_date
        )
        return NotificationResponse.model_validate(notification)

    async def get_notification(self, notification_id: int) -> Optional[NotificationResponse]:
        """알림 조회"""
        notification = await self.repository.get_by_id(notification_id)
        if not notification:
            return None
        return NotificationResponse.model_validate(notification)

    async def get_public_notification(self, notification_id: int) -> Optional[NotificationResponse]:
        """공개된 알림 조회 (유저용)"""
        notification = await self.repository.get_by_id_with_open_filter(notification_id, is_open=True)
        if not notification:
            return None
        return NotificationResponse.model_validate(notification)

    async def get_all_notifications(
        self, skip: int = 0, limit: int = 100
    ) -> List[NotificationResponse]:
        """모든 알림 조회"""
        notifications = await self.repository.get_all(skip=skip, limit=limit)
        return [
            NotificationResponse.model_validate(n) for n in notifications
        ]

    async def get_public_notifications(
        self, limit: int = 100
    ) -> List[NotificationResponse]:
        """공개된 알림 목록 조회 (유저용)"""
        notifications = await self.repository.get_all_with_open_filter(limit=limit, is_open=True)
        return [
            NotificationResponse.model_validate(n) for n in notifications
        ]

    async def get_notifications_by_writer(
        self, writer_id: str, skip: int = 0, limit: int = 100
    ) -> List[NotificationResponse]:
        """작성자별 알림 조회"""
        notifications = await self.repository.get_by_writer_id(
            writer_id=writer_id, skip=skip, limit=limit
        )
        return [
            NotificationResponse.model_validate(n) for n in notifications
        ]

    async def update_notification(
        self, notification_id: int, data: NotificationUpdate
    ) -> Optional[NotificationResponse]:
        """알림 수정"""
        notification = await self.repository.update(
            notification_id=notification_id,
            title=data.title,
            content=data.content,
            end_date=data.end_date
        )
        if not notification:
            return None
        return NotificationResponse.model_validate(notification)

    async def delete_notification(self, notification_id: int) -> bool:
        """알림 삭제"""
        return await self.repository.delete(notification_id)

    async def get_total_count(self) -> int:
        """전체 알림 개수"""
        return await self.repository.count()

    async def get_writer_count(self, writer_id: str) -> int:
        """작성자별 알림 개수"""
        return await self.repository.count_by_writer_id(writer_id)

    async def toggle_is_open(
        self, notification_id: int, is_open: bool
    ) -> Optional[NotificationResponse]:
        """알림 읽음 상태 변경"""
        notification = await self.repository.toggle_is_open(notification_id, is_open)
        if not notification:
            return None
        return NotificationResponse.model_validate(notification)

    async def get_notifications_with_cursor(
        self,
        cursor: Optional[int] = None,
        limit: int = 20,
        status: str = "all"
    ) -> PaginatedResponse[NotificationResponse]:
        """커서 기반 페이지네이션으로 알림 조회
        
        Args:
            cursor: 마지막으로 조회한 notification_id
            limit: 조회할 개수
            status: 'open', 'close', 'all' 중 하나
        """
        # limit+1로 조회하여 has_next 확인
        notifications = await self.repository.get_with_cursor(
            cursor=cursor,
            limit=limit,
            status=status
        )
        
        # has_next 확인
        has_next = len(notifications) > limit
        
        # limit만큼만 반환
        result_notifications = notifications[:limit]
        
        return PaginatedResponse(
            has_next=has_next,
            values=[NotificationResponse.model_validate(n) for n in result_notifications]
        )
