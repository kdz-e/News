from fastapi import APIRouter
from crud.news import get_categories
from config.db_conf import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from crud import news,news_cache
from fastapi import Query,Request,HTTPException

#接口实现流程
#1.模块化路由
#2.定义路由函数模型类
#3.实现路由函数的逻辑
#4.返回响应


#模块化路由   之后要在main.py中注册路由
#新闻api路由实例  prefix 路由前缀  tags 路由分组标签
router = APIRouter(prefix="/api/news", tags=["news"])

@router.get("/categories")
# 查询新闻分类列表
async def get_categories(db: AsyncSession=Depends(get_db), skip: int = 0, limit: int = 100):
    # 从数据库中查询新闻分类列表
    categories = await news.get_categories(db, skip, limit)
    return  {
        "code": 200,
        "msg": "success",
        "data": categories
    } 
    
@router.get("/list")
# 分页查询新闻列表
async def get_news_list(
        db: AsyncSession=Depends(get_db),
        category_id: int = Query(...,alias="categoryId"),
        page: int = 1, 
        page_size: int = Query(10,alias="pageSize"),le=100):
    # 从数据库中查询新闻列表
    offset = (page - 1) * page_size
    news_list = await news.get_news_list(db, category_id, offset, page_size)
    total = await news.get_news_count(db, category_id)
    hasMore = total > offset + page_size
    return  {
        "code": 200,
        "msg": "success",
        "data": {
            'list': news_list,
            'total': total,
            'hasMore': hasMore
        }
    } 

@router.get("/detail")
# 查询新闻详情
async def get_news_detail(
        db: AsyncSession=Depends(get_db),
        news_id: int = Query(...,alias="id")):
    # 从数据库中查询新闻详情
    news_detail = await news.get_news_detail(db, news_id)
    if not news_detail:
        raise HTTPException(status_code=404, detail="新闻不存在")
    # 增加新闻浏览量
    views_result = await news.increment_news_views(db, news_detail.id)
    if not views_result:
        raise HTTPException(status_code=404, detail="增加浏览量失败")
    # 查询相关新闻
    related_news = await news.get_related_news(db, news_id, news_detail.category_id)


    return  {
        "code": 200,
        "msg": "success",
        "data": {
            'id':news_detail.id,
            'title':news_detail.title,
            'content':news_detail.content,
            'image':news_detail.image,
            'author':news_detail.author,
            'publishTime':news_detail.publish_time,
            'categoryId':news_detail.category_id,
            'views':news_detail.views,
            'relatedNews':related_news
        }
    } 