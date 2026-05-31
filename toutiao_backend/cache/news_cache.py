from typing import Any, Dict

from config.cache_conf import set_cache, get_json_cache



CATEGORIES_KEY = "news:categories"

#获取新闻分类缓存
async def get_cached_categories():
    return await get_json_cache(CATEGORIES_KEY)

#写入新闻分类缓存
async def set_cached_categories(data: list[Dict[str, Any]],expire: int = 7200):
    """
    写入新闻分类缓存
    :param data: 新闻分类数据
    :param expire: 过期时间,默认2小时
    :return: 写入结果
    """
    await set_cache(CATEGORIES_KEY, data, expire)
    return data
