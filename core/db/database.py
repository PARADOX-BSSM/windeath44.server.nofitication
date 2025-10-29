from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from typing import AsyncGenerator
import os
from dotenv import load_dotenv

load_dotenv()

# 데이터베이스 URL 설정 (환경 변수 사용 권장)
# 비동기 드라이버 사용: mysql+aiomysql://user:password@localhost:3306/notification_db
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+aiomysql://root:password@localhost:3306/notification_db"
)

# 비동기 MySQL 엔진 생성
async_engine = create_async_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # 연결 유효성 검사
    pool_recycle=3600,  # 1시간마다 연결 재활용
    echo=True,  # SQL 로그 출력 (개발 시 유용, 프로덕션에서는 False 권장)
    pool_size=20,  # 연결 풀 크기
    max_overflow=10,  # 최대 오버플로우
)

# 비동기 세션 팩토리
AsyncSessionLocal = async_sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """비동기 데이터베이스 세션 의존성"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """데이터베이스 초기화 (테이블 생성)"""
    from app.notification.model.notification import Base

    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
