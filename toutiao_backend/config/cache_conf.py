import json
from typing import Any

import redis.asyncio as redis

REDIS_HOST = 'localhost'
REDIS_PORT = 6379
REDIS_DB = 0


#创建redis连接对象
redis_client = redis.Redis(
        host=REDIS_HOST,   # redis主机地址
        port=REDIS_PORT,   # redis端口号
        db=REDIS_DB,       # redis数据库索引
        decode_responses=True)  # 解码redis响应为字符串


#读取:字符串
async def get_cache(key: str):
    try:
        return await redis_client.get(key)
    except Exception as e:
        print(f"获取缓存失败: {e}")
        return None
    
#获取缓存:列表或字典
async def get_json_cache(key: str):
    try:
        data = await redis_client.get(key)
        if data:
            return json.loads(data)
        return None
    except Exception as e:
        print(f"获取缓存JSON失败: {e}")
        return None
    

#设置缓存
async def set_cache(key: str, value: Any, expire: int = 3600):
    try:
        if isinstance(value, (list, dict)):
            # 列表或字典，转换为JSON字符串
            value = json.dumps(value, ensure_ascii=False)
            await redis_client.set(key, value, expire)
            return True
    except Exception as e:
        print(f"设置缓存失败: {e}")
        return False


