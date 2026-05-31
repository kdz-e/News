from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from config.db_conf import get_db
from models import history
from models.users import User
from utils.auth import get_current_user
from utils.response import success_response
from schemas.history import HistoryAddRequest, HistoryNewsItemResponse
from crud import history 
from schemas.history import HistoryListRequest

router = APIRouter(prefix="/api/history",tags=["history"])

#添加历史记录
@router.post("/add")
async def add_history(
        data: HistoryAddRequest,
        db: AsyncSession=Depends(get_db), 
        user: User = Depends(get_current_user)
        ):
    result = await history.add_news_history(db, user.id, data.news_id)
    return success_response(message="添加历史记录成功", data=result)


# 获取历史记录列表
@router.get("/list")
async def get_history_list(
        page: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, alias="pageSize"),
        db: AsyncSession=Depends(get_db), 
        user: User = Depends(get_current_user)
        ):
    rows, total = await history.get_history_list(db, user.id, page, page_size)
    has_more = total >page * page_size 
    history_list = [HistoryNewsItemResponse.model_validate({
            **news.__dict__,
            'history_id':history_id,
            'view_time':view_time
            }) for news, view_time, history_id in rows]
    data = HistoryListRequest(list=history_list,total=total,hasMore=has_more)
    return success_response(data=data)


# 删除历史记录
@router.delete("/delete/{news_id}")
async def delete_history(
        news_id: int,           #!!!!!!
        db: AsyncSession=Depends(get_db), 
        user: User = Depends(get_current_user)
        ):
    result = await history.delete_news_history(db, user.id, news_id)
    if not result:
        raise HTTPException(status_code=404, detail="历史记录不存在")
    return success_response(message="删除历史记录成功")


#清空历史记录
@router.delete("/clear")
async def clear_history(
        db: AsyncSession=Depends(get_db), 
        user: User = Depends(get_current_user)
        ):
    await history.clear_news_history(db, user.id)
    return success_response(message="清空历史记录成功")
