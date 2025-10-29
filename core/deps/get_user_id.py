from fastapi import HTTPException, status, Header

async def get_user_id(user_id: str = Header(..., alias="user-id")) -> str:
    """Header에서 user-id를 추출하는 의존성"""
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="user-id header is required"
        )
    return user_id
