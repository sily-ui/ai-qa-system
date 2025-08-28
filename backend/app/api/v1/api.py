from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, conversations, messages, upload

api_router = APIRouter()

# 认证相关路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])

# 用户相关路由
api_router.include_router(users.router, prefix="/users", tags=["用户管理"])

# 对话相关路由
api_router.include_router(conversations.router, prefix="/conversations", tags=["对话管理"])

# 消息相关路由
api_router.include_router(messages.router, prefix="/messages", tags=["消息管理"])

# 文件上传路由
api_router.include_router(upload.router, prefix="/upload", tags=["文件上传"])