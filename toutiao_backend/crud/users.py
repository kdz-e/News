from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from fastapi import status
from streamlit import user
from models.users import User
from fastapi import HTTPException
from schemas.users import UpdatePasswordRequest, UserRequest, UserUpdateRequest
from utils.security import get_hash_password
import uuid
from datetime import datetime, timedelta
from models.users import UserToken
from utils.security import verify_password


# 根据用户名查询用户
async def get_user_by_username(db: AsyncSession, username: str):
    query = select(User).where(User.username == username)
    result = await db.execute(query)
    return result.scalar_one_or_none()

# 创建用户
async def create_user(db: AsyncSession, user_data: UserRequest):
    # 对密码进行加密
    hashed_password = get_hash_password(user_data.password)
    # 创建用户
    user = User(username=user_data.username, password=hashed_password)
    db.add(user)
    await db.commit()  # 提交事务，确保用户被创建
    await db.refresh(user)  # 刷新用户信息，确保密码被加密存储
    return user

#生成token
async def create_token(db: AsyncSession, user_id: int):
    token = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(days=7)  # 7天过期
    query = select(UserToken).where(UserToken.user_id == user_id)
    result = await db.execute(query)
    user_token = result.scalar_one_or_none()
    if user_token:
        user_token.token = token
        user_token.expires_at = expires_at
    else:
        user_token = UserToken(user_id=user_id, token=token, expires_at=expires_at)
        db.add(user_token)
        await db.commit()
    return token
   
async def authenticate_user(db: AsyncSession, user_name: str, password: str):
    # 从数据库中查询用户名是否存在
    user = await get_user_by_username(db, user_name)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户名不存在")
    # 验证密码
    if not verify_password(password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="密码错误")
    return user


# 获取用户信息，根据token
async def get_user_by_token(db: AsyncSession, token: str):
    query = select(UserToken).where(UserToken.token == token)  # 查询token是否存在
    result = await db.execute(query)  # 执行查询
    db_token = result.scalar_one_or_none()  
    if not db_token or db_token.expires_at < datetime.now():
        return None
    # 查询用户是否存在
    query = select(User).where(User.id == db_token.user_id)
    result = await db.execute(query)
    return result.scalar_one_or_none()


# 更新用户信息
async def update_user(db: AsyncSession, username: str, user_data: UserUpdateRequest):
    query =update(User).where(User.username == username).values(**user_data.model_dump(
        exclude_unset=True,
        exclude_none=True,
    ))
    result = await db.execute(query)
    await db.commit()
    #检查是否更新成功
    if result.rowcount == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户名不存在")
    # 刷新用户信息
    user = await get_user_by_username(db, username)
    return user


# 更新用户密码
async def update_password(db: AsyncSession, user: User, old_password: str, new_password: str):
    # 验证旧密码
    if not verify_password(old_password, user.password):
        return False
    # 加密新密码
    hashed_new_password = get_hash_password(new_password)
    # 更新用户密码
    user.password = hashed_new_password
    db.add(user)
    await db.commit()
    await db.refresh(user)  # 刷新用户信息，确保密码被加密存储
    return True
    