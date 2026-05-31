from fastapi import HTTPException, Header, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from streamlit import status
from config.db_conf import get_db
from crud.users import get_user_by_token


# 获取当前用户
async def get_current_user(
        authorization: str = Header(..., alias="Authorization"), 
        db: AsyncSession = Depends(get_db)):
    token = authorization.replace("Bearer ", "")
    user = await get_user_by_token(db, token)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_UNAUTHORIZED, detail="用户不存在")
    return user