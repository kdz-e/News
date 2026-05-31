from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from schemas.base import NewsItemBase


# 收藏检查响应模型
class FavoriteCheckResponse(BaseModel):
    isFavorite: bool=Field(..., alias="isFavorite")
    
#添加收藏请求模型
class FavoriteAddRequest(BaseModel):
    news_id: int=Field(..., alias="newsId")

# 收藏新闻项响应模型
class FavoriteNewsItemResponse(NewsItemBase):
    favorite_id: int=Field(..., alias="favoriteId")
    favorite_time:datetime = Field(..., alias="favoriteTime")

    model_config = ConfigDict(from_attributes=True,populate_by_name=True)


# 收藏列表响应模型
class FavoriteListResponse(BaseModel):
    list: list[FavoriteNewsItemResponse]
    total: int
    has_more: bool=Field(..., alias="hasMore")

    model_config = ConfigDict(from_attributes=True,populate_by_name=True)
