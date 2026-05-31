from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

# 数据库url
ASYNC_DATABASE_URL = "mysql+aiomysql://root:123456@localhost:3306/news_app?charset=utf8"
# 创建异步数据库引擎
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True,  # 打印sql语句
    pool_size=10,  # 连接池大小
    max_overflow=20  # 最大溢出连接数
    )

# 创建异步会话工厂
AsyncSessionLocal=async_sessionmaker(
    bind=async_engine,  # 绑定异步引擎
    class_=AsyncSession,  #指定使用异步会话类
    expire_on_commit=False  # 禁用会话过期，确保会话在请求完成后保持打开
)

#依赖项
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session  # 返回会话对象
            await session.commit()  # 提交事务
        except Exception :
            await session.rollback()  # 回滚事务
            raise
        finally:
            await session.close()  # 关闭会话