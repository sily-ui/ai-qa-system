from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from datetime import datetime
from typing import Union
import traceback
from app.schemas.api_models import ErrorResponse


class APIException(Exception):
    """自定义API异常"""
    def __init__(self, error: str, message: str, detail: str = None, status_code: int = 500):
        self.error = error
        self.message = message
        self.detail = detail
        self.status_code = status_code
        super().__init__(self.message)


async def api_exception_handler(request: Request, exc: APIException) -> JSONResponse:
    """自定义API异常处理器"""
    error_response = ErrorResponse(
        error=exc.error,
        message=exc.message,
        detail=exc.detail,
        timestamp=datetime.utcnow()
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=jsonable_encoder(error_response.dict())
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """HTTP异常处理器"""
    # 根据状态码确定错误类型
    error_type_map = {
        400: "validation_error",
        401: "authentication_error",
        403: "authorization_error",
        404: "not_found_error",
        422: "validation_error",
        500: "internal_server_error"
    }
    
    error_type = error_type_map.get(exc.status_code, "unknown_error")
    
    error_response = ErrorResponse(
        error=error_type,
        message=str(exc.detail),
        detail=None,
        timestamp=datetime.utcnow()
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=jsonable_encoder(error_response.dict())
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """通用异常处理器"""
    # 记录详细错误信息（用于调试）
    error_detail = traceback.format_exc()
    
    error_response = ErrorResponse(
        error="internal_server_error",
        message="服务器内部错误",
        detail="请联系系统管理员" if not hasattr(exc, '__debug__') else str(exc),
        timestamp=datetime.utcnow()
    )
    
    return JSONResponse(
        status_code=500,
        content=jsonable_encoder(error_response.dict())
    )


async def validation_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """验证异常处理器"""
    error_response = ErrorResponse(
        error="validation_error",
        message="请求参数验证失败",
        detail=str(exc),
        timestamp=datetime.utcnow()
    )
    
    return JSONResponse(
        status_code=422,
        content=jsonable_encoder(error_response.dict())
    )


# 常用的异常类
class ValidationError(APIException):
    """验证错误"""
    def __init__(self, message: str, detail: str = None):
        super().__init__("validation_error", message, detail, 400)


class AuthenticationError(APIException):
    """认证错误"""
    def __init__(self, message: str = "认证失败", detail: str = None):
        super().__init__("authentication_error", message, detail, 401)


class AuthorizationError(APIException):
    """授权错误"""
    def __init__(self, message: str = "权限不足", detail: str = None):
        super().__init__("authorization_error", message, detail, 403)


class NotFoundError(APIException):
    """资源不存在错误"""
    def __init__(self, message: str = "资源不存在", detail: str = None):
        super().__init__("not_found_error", message, detail, 404)


class BusinessError(APIException):
    """业务逻辑错误"""
    def __init__(self, message: str, detail: str = None):
        super().__init__("business_error", message, detail, 400)


class ServiceError(APIException):
    """服务错误"""
    def __init__(self, message: str = "服务暂时不可用", detail: str = None):
        super().__init__("service_error", message, detail, 503)