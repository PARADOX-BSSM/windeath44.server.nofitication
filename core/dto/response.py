from typing import Generic, TypeVar, Optional
from pydantic import BaseModel

T = TypeVar('T')


class ApiResponse(BaseModel, Generic[T]):
    """공통 API 응답 스키마"""
    message: str
    data: Optional[T] = None

    @classmethod
    def success(cls, message: str, data: Optional[T] = None) -> "ApiResponse[T]":
        """성공 응답 생성"""
        return cls(message=message, data=data)

    @classmethod
    def created(cls, message: str = "Resource created successfully") -> "ApiResponse[None]":
        """생성 성공 응답 (POST)"""
        return cls(message=message, data=None)

    @classmethod
    def updated(cls, message: str = "Resource updated successfully") -> "ApiResponse[None]":
        """수정 성공 응답 (PUT/PATCH)"""
        return cls(message=message, data=None)

    @classmethod
    def deleted(cls, message: str = "Resource deleted successfully") -> "ApiResponse[None]":
        """삭제 성공 응답 (DELETE)"""
        return cls(message=message, data=None)
