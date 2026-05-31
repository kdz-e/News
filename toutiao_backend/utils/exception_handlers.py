from fastapi import HTTPException
from pymysql import IntegrityError
from utils.exception import general_exception_handler, http_exception_handler, integrity_error_handler
from sqlalchemy.exc import SQLAlchemyError
from utils.exception import sqlalchemy_error_handler






def register_exception_handlers(app):
    """
    注册异常处理函数
    """
    #app.add_exception_handler(异常类型, 异常处理函数)  #其他异常
    app.add_exception_handler(HTTPException, http_exception_handler)  #业务
    app.add_exception_handler(IntegrityError, integrity_error_handler)  #数据完整性异常
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)  #数据库异常
    app.add_exception_handler(Exception, general_exception_handler)  #其他异常
