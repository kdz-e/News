from sqlalchemy import delete, func, select

from sqlalchemy.ext.asyncio import AsyncSession
from models.favorite import Favorite
from models.news import News

# 检查用户是否收藏了新闻
async def is_news_favorite(
        db: AsyncSession,
        user_id: int,
        news_id: int):
    """
    检查用户是否收藏了新闻
    """
    query = select(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.news_id == news_id
    )
    result = await db.execute(query)
    return result.scalar_one_or_none() is not None


# 添加收藏
async def add_news_favorite(
        db: AsyncSession,
        user_id: int,
        news_id: int):
    """
    添加收藏
    """
    favorite = Favorite(
        user_id=user_id,
        news_id=news_id
    )
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)
    return favorite


# 取消收藏
async def remove_news_favorite(
        db: AsyncSession,
        user_id: int,
        news_id: int):
    """
    取消收藏
    """
    stmt=delete(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.news_id == news_id
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount>0


# 获取收藏列表
async def get_favorite_list(
        db: AsyncSession,
        user_id: int,
        page: int=1,
        page_size: int=10):
    """
    获取收藏列表
    """
    #总条数
    count_query = select(func.count()).where(
        Favorite.user_id == user_id)
    count_result=await db.execute(count_query)
    total=count_result.scalar_one()
    #获取收藏列表
    offset = (page - 1) * page_size
    query =(select(News, Favorite.created_at.label("favorite_time"),Favorite.id.label("favorite_id"))
            .join(Favorite, News.id == Favorite.news_id)
            .where(Favorite.user_id == user_id)
            .order_by(Favorite.created_at.desc())
            .offset(offset).limit(page_size))
    result = await db.execute(query)
    rows=result.all()
    return rows,total


# 清空收藏
async def remove_all_favorite(
        db: AsyncSession,
        user_id: int):
    """
    清空收藏
    """
    stmt=delete(Favorite).where(
        Favorite.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount or 0  #返回删除的行数


