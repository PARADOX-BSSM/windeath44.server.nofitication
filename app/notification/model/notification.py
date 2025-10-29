from datetime import datetime
from sqlalchemy import BigInteger, String, Text, DateTime, Boolean, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Notification(Base):
    __tablename__ = "notification"

    notification_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )

    writer_id: Mapped[str] = mapped_column(String(255), nullable=False)

    title: Mapped[str] = mapped_column(String(255), nullable=False)

    content: Mapped[str] = mapped_column(Text, nullable=False)

    is_open: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="0"
    )

    end_date: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now()
    )

    def __repr__(self) -> str:
        return (
            f"Notification(notification_id={self.notification_id}, "
            f"writer_id='{self.writer_id}', title='{self.title}')"
        )