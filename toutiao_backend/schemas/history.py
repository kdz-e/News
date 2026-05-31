from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from schemas.base import NewsItemBase


# 添加历史记录请求模型
class HistoryAddRequest(BaseModel):
    news_id: int = Field(..., alias="newsId")

# 历史记录新闻项响应模型
class HistoryNewsItemResponse(NewsItemBase):
    history_id: int=Field(alias="historyId")
    view_time: datetime = Field(alias="viewTime")

    model_config = ConfigDict(from_attributes=True,populate_by_name=True)



# 获取历史记录列表请求模型
class HistoryListRequest(BaseModel):
    list: list[HistoryNewsItemResponse]
    total: int
    has_more: bool=Field(alias="hasMore")

    model_config = ConfigDict(from_attributes=True,populate_by_name=True)
