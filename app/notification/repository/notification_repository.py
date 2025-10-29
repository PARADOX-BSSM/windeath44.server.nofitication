from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from datetime import datetime
from app.notification.model.notification import Notification


class NotificationRepository:
    """Notification 비동기 데이터 접근 레이어"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, writer_id: str, title: str, content: str, end_date) -> Notification:
        """알림 생성"""
        notification = Notification(
            writer_id=writer_id,
            title=title,
            content=content,
            end_date=end_date
        )
        self.db.add(notification)
        await self.db.flush()
        await self.db.refresh(notification)
        return notification

    async def get_by_id(self, notification_id: int) -> Optional[Notification]:
        """ID로 알림 조회"""
        result = await self.db.execute(
            select(Notification).where(
                Notification.notification_id == notification_id
            )
        )
        return result.scalar_one_or_none()

    async def get_by_id_with_open_filter(self, notification_id: int, is_open: bool = True) -> Optional[Notification]:
        """ID로 알림 조회 (is_open 필터링, end_date 체크)"""
        result = await self.db.execute(
            select(Notification).where(
                Notification.notification_id == notification_id,
                Notification.is_open == is_open,
                Notification.end_date >= datetime.now()
            )
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Notification]:
        """모든 알림 조회 (페이징)"""
        result = await self.db.execute(
            select(Notification).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def get_all_with_open_filter(self, skip: int = 0, limit: int = 100, is_open: bool = True) -> List[Notification]:
        """모든 알림 조회 (is_open 필터링, end_date 체크)"""
        result = await self.db.execute(
            select(Notification)
            .where(
                Notification.is_open == is_open,
                Notification.end_date >= datetime.now()
            )
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_writer_id(
        self, writer_id: str, skip: int = 0, limit: int = 100
    ) -> List[Notification]:
        """작성자별 알림 조회"""
        result = await self.db.execute(
            select(Notification)
            .where(Notification.writer_id == writer_id)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def update(
        self,
        notification_id: int,
        title: Optional[str] = None,
        content: Optional[str] = None,
        end_date: Optional = None
    ) -> Optional[Notification]:
        """알림 수정"""
        notification = await self.get_by_id(notification_id)
        if not notification:
            return None

        if title is not None:
            notification.title = title
        if content is not None:
            notification.content = content
        if end_date is not None:
            notification.end_date = end_date

        await self.db.flush()
        await self.db.refresh(notification)
        return notification

    async def delete(self, notification_id: int) -> bool:
        """알림 삭제"""
        notification = await self.get_by_id(notification_id)
        if not notification:
            return False

        await self.db.delete(notification)
        await self.db.flush()
        return True

    async def count(self) -> int:
        """전체 알림 개수"""
        result = await self.db.execute(
            select(func.count()).select_from(Notification)
        )
        return result.scalar_one()

    async def count_by_writer_id(self, writer_id: str) -> int:
        """작성자별 알림 개수"""
        result = await self.db.execute(
            select(func.count())
            .select_from(Notification)
            .where(Notification.writer_id == writer_id)
        )
        return result.scalar_one()

    async def toggle_is_open(
        self, notification_id: int, is_open: bool
    ) -> Optional[Notification]:
        """알림 읽음 상태 변경"""
        notification = await self.get_by_id(notification_id)
        if not notification:
            return None

        notification.is_open = is_open
        await self.db.flush()
        await self.db.refresh(notification)
        return notification

    async def get_with_cursor(
        self, 
        cursor: Optional[int] = None, 
        limit: int = 20,
        status: Optional[str] = None
    ) -> List[Notification]:
        """커서 기반 페이지네이션으로 알림 조회
        
        Args:
            cursor: 마지막으로 조회한 notification_id (이 값보다 작은 ID를 조회)
            limit: 조회할 개수 (has_next 확인을 위해 limit+1 개 조회)
            status: 'open', 'close', 'all' 중 하나
        """
        query = select(Notification)
        
        # status 필터링
        if status == "open":
            query = query.where(Notification.is_open == True)
        elif status == "close":
            query = query.where(Notification.is_open == False)
        # status == "all"인 경우 필터링 없음
        
        # 커서 기반 필터링
        if cursor is not None:
            query = query.where(Notification.notification_id < cursor)
        
        # 정렬 및 limit (limit+1로 has_next 확인)
        # updated_at 기준 내림차순, notification_id는 서브 정렬
        query = query.order_by(Notification.updated_at.desc(), Notification.notification_id.desc()).limit(limit + 1)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
