from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from crud import users
from schemas.users import UpdatePasswordRequest, UserRequest, UserUpdateRequest
from fastapi import status
from config.db_conf import get_db
from schemas.users import UserResponse
from models.users import User
from utils.response import success_response
from schemas.users import UserInfoResponse
from utils.auth import get_current_user
#用户api路由实例  prefix 路由前缀  tags 路由分组标签
router = APIRouter(prefix="/api/user", tags=["users"])


@router.post("/register")
# 注册用户
async def register(
        user_data: UserRequest,
        db: AsyncSession=Depends(get_db),
        ):
    # 从数据库中查询用户名是否存在
    existing_user = await users.get_user_by_username(db, user_data.username)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在")
    # 创建新用户
    user = await users.create_user(db, user_data)
    # 生成token
    token = await users.create_token(db, user.id)
    response_data = UserResponse(token=token, user_info=UserInfoResponse.model_validate(user))
    return  success_response(message="注册成功", data=response_data)


@router.post("/login")
# 登录用户
async def login(
        user_data: UserRequest,
        db: AsyncSession=Depends(get_db),
        ):
    # 从数据库中查询用户名是否存在,并验证密码
    user = await users.authenticate_user(db, user_data.username, user_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    # 生成token
    token = await users.create_token(db, user.id)
    response_data = UserResponse(token=token, user_info=UserInfoResponse.model_validate(user))
    return  success_response(message="登录成功", data=response_data)


@router.get("/info")
# 获取用户信息
async def get_user_info(
        user: User = Depends(get_current_user)
        ):
    return  success_response(message="用户信息获取成功", data=UserInfoResponse.model_validate(user))


@router.put("/update")
# 更新用户信息   验证token，更新数据，定义pydantic模型，返回成功响应
async def update_user_info(
        user_data: UserUpdateRequest,
        db: AsyncSession=Depends(get_db),
        user: User = Depends(get_current_user)
        ):
    # 更新用户信息
    user = await users.update_user(db, user.username, user_data)
    return  success_response(message="用户信息更新成功", data=UserInfoResponse.model_validate(user))


@router.put("/password")
# 更新用户密码
async def update_password(
        password_data: UpdatePasswordRequest,
        db: AsyncSession=Depends(get_db),
        user: User = Depends(get_current_user)
        ):
    res_change_pwd = await users.update_password(db, user, password_data.old_password, password_data.new_password)
    if not res_change_pwd:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="旧密码错误")
    return  success_response(message="密码更新成功")
