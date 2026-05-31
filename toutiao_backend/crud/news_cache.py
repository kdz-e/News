from sqlalchemy.ext.asyncio import AsyncSession
from models.news import Category
from sqlalchemy import text, select
from models.news import News
from sqlalchemy import func,update
from fastapi.encoders import jsonable_encoder
from cache.news_cache import get_cached_categories,set_cached_categories


# 查询所有新闻分类
async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100):
    # 先从缓存中获取
    cached_categories = await get_cached_categories()
    if cached_categories:
        return cached_categories
    stmt=select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories = result.scalars().all() 
    # 写入缓存
    if categories:
        categories =jsonable_encoder(categories)
        await set_cached_categories(categories)
    return categories


#查询指定分类新闻列表
async def get_news_list(
        db: AsyncSession, category_id: int, 
        skip: int = 0, 
        limit: int = 10):
    stmt=select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all() 

#查询指定分类新闻数量
async def get_news_count(db: AsyncSession, category_id: int):
    stmt=select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()

#查询指定新闻详情
async def get_news_detail(db: AsyncSession, news_id: int):
    stmt=select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

#增加指定新闻的浏览量
async def increment_news_views(db: AsyncSession, news_id: int):
    stmt=update(News).where(News.id == news_id).values(views=News.views+1)
    result = await db.execute(stmt)
    await db.commit()
     
    return result.rowcount>0# 是否有行被更新

#查询指定新闻相关的其他新闻
async def get_related_news(db: AsyncSession, news_id: int, category_id: int,limit: int = 5):
    stmt=select(News).where(News.category_id == category_id,News.id != news_id).order_by(News.views.desc()).limit(limit)
    result = await db.execute(stmt)
    # return result.scalars().all()   # 返回相关新闻所有内容
    related_news = result.scalars().all()
    related_news_list = [
        {
            'id': news.id,
            'title': news.title,
            'description': news.description,
            'image': news.image,
            'author': news.author,
            'publishTime': news.publish_time,
            'categoryId': news.category_id,
            'views': news.views,
        }
        for news in related_news
    ]
    return related_news_list
