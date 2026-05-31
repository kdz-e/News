from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

# 成功响应
def success_response(message: str="success", data= None):
    content = {'code': 200, 
               'msg': message, 
               'data': data}
    return JSONResponse(content=jsonable_encoder(content))
   
