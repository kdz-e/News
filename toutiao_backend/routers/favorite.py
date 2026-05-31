from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from streamlit import status
from config.db_conf import get_db
from models.users import User
from schemas.favorite import FavoriteAddRequest, FavoriteCheckResponse, FavoriteListResponse
from crud import favorite
from utils.auth import get_current_user
from utils.response import success_response



router = APIRouter(prefix="/api/favorite",tags=["favorite"])

# 检查新闻是否被收藏
@router.get("/check")
async def check_favorite(
        news_id: int=Query(..., alias="newsId"), 
        db: AsyncSession=Depends(get_db), 
        user: User = Depends(get_current_user)):
    
    is_favorite = await favorite.is_news_favorite(db, user.id, news_id)
    return success_response(message="检查收藏成功", data=FavoriteCheckResponse(isFavorite=is_favorite))


# 添加收藏
@router.post("/add")
async def add_favorite(
        data: FavoriteAddRequest,
        db: AsyncSession=Depends(get_db), 
        user: User = Depends(get_current_user)
        ):
    result = await favorite.add_news_favorite(db, user.id, data.news_id)
    return success_response(message="添加收藏成功", data=result)


#取消收藏
@router.delete("/remove")
async def remove_favorite(
        news_id: int=Query(..., alias="newsId"),
        db: AsyncSession=Depends(get_db), 
        user: User = Depends(get_current_user)
        ):
    result = await favorite.remove_news_favorite(db, user.id, news_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="收藏不存在")
    return success_response(message="取消收藏成功")


# 获取收藏列表
@router.get("/list")
async def get_favorite_list(
        page: int=Query(1,ge=1),
        page_size: int=Query(10, alias="pageSize",ge=1),
        db: AsyncSession=Depends(get_db), 
        user: User = Depends(get_current_user)):
    rows,total = await favorite.get_favorite_list(db, user.id, page, page_size)
    favorite_list=[{**news.__dict__,
            'favorite_id':favorite_id,
            'favorite_time':favorite_time
            } for news,favorite_time,favorite_id in rows]
    has_more = total > page * page_size
    data = FavoriteListResponse(list=favorite_list,total=total,has_more=has_more)
    return success_response(message="获取收藏列表成功", data=data)


#清空收藏
@router.delete("/clear")
async def clear_favorite(
        db: AsyncSession=Depends(get_db), 
        user: User = Depends(get_current_user)):
    result = await favorite.remove_all_favorite(db, user.id)
    return success_response(f"清空收藏成功，删除了{result}条收藏")
   
