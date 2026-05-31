from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from streamlit import status
from models import history
from sqlalchemy import delete, func, select
from models.history import History
from models.news import News


# 添加历史记录
async def add_news_history(db: AsyncSession, user_id: int, news_id: int):
    """
    添加新闻历史记录
    """
    # 检查新闻是否存在
    stmt = select(History).where(History.news_id == news_id, History.user_id == user_id)
    result = await db.execute(stmt)
    existing_history = result.scalar_one_or_none()
    # 如果历史记录存在，更新查看时间
    if existing_history:
        existing_history.view_time=datetime.now()
        await db.commit()
        await db.refresh(existing_history)
        return existing_history
    # 如果历史记录不存在，创建新记录
    else:
        new_history = History(
            user_id=user_id,
            news_id=news_id,
            view_time=datetime.now()
        )
        db.add(new_history)
        await db.commit()
        await db.refresh(new_history)
        return new_history

    
# 获取历史记录列表
async def get_history_list(db: AsyncSession, user_id: int, page: int=1, page_size: int=10):
    """
    获取历史记录列表
    """
    # 查询总记录数
    offset = (page - 1) * page_size
    count_stmt = select(func.count(History.id)).where(History.user_id == user_id)
    count_result = await db.execute(count_stmt)
    total = count_result.scalar_one()
    # 构建查询语句
    stmt = (select(News, History.view_time.label("view_time"), History.id.label("history_id"))
            .join(History,History.news_id == News.id)
            .where(History.user_id == user_id)
            .order_by(History.view_time.desc()).offset(offset).limit(page_size))
    result = await db.execute(stmt)
    history_list = result.all()
    return history_list, total


# 删除历史记录
async def delete_news_history(db: AsyncSession, user_id: int, news_id: int):
    """
    删除新闻历史记录
    """
    stmt = delete(History).where(History.user_id == user_id, History.news_id == news_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount>0


# 清空历史记录
async def clear_news_history(db: AsyncSession, user_id: int):
    """
    清空用户历史记录
    """
    stmt = delete(History).where(History.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount or 0
    
   
