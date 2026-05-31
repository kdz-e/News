from fastapi import FastAPI
from routers import news,users
from fastapi.middleware.cors import CORSMiddleware
from routers import favorite
from models import history
from utils.exception_handlers import register_exception_handlers
from routers import history
import os
from openai import OpenAI



app = FastAPI()



# 注册异常处理函数
register_exception_handlers(app)

# 跨域配置CORS 中间件，解决跨域请求问题
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源访问
    allow_credentials=True,  # 允许发送包含凭证的请求（如cookie、Authorization头等）
    allow_methods=["*"],  # 允许所有HTTP方法
    allow_headers=["*"],  # 允许所有请求头
)




@app.get("/")
async def root():
    return {"message": "Hello World"}

#注册路由
app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)
app.include_router(history.router)



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000) 