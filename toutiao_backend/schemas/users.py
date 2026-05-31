from pydantic import BaseModel, Field
from fastapi import Query
from pydantic import ConfigDict
from typing import Optional

class UserRequest(BaseModel):
    username: str 
    password: str 

class UserInfoBase(BaseModel):
    """
    用户信息基础数据模型
    """
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    avatar: Optional[str] = Field(None, max_length=255, description="头像URL")
    gender: Optional[str] = Field(None, max_length=10, description="性别")
    bio: Optional[str] = Field(None, max_length=500, description="个人简介")

#user_info对应的类
class UserInfoResponse(UserInfoBase):
    id: int
    username: str
    #模型类配置
    model_config = ConfigDict(
        from_attributes=True)  # 允许从模型实例创建模型


#data数据类型
class UserResponse(BaseModel):
    token: str
    user_info: UserInfoResponse=Field(...,alias="userInfo")

    #模型类配置
    model_config = ConfigDict(
        populate_by_name=True,  # 允许通过属性名访问字段
        from_attributes=True)  # 允许从模型实例创建模型


# 更新用户信息请求模型
class UserUpdateRequest(BaseModel):
    nickname:str=None
    avatar:str=None
    gender:str=None
    bio:str=None
    phone:str=None


#更新密码请求模型
class UpdatePasswordRequest(BaseModel):
    old_password: str=Field(..., description="旧密码",alias="oldPassword")
    new_password: str=Field(..., description="新密码",alias="newPassword")
