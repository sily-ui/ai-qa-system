from fastapi import APIRouter

# 导入新的API接口
from app.api.endpoints import health, chat, documents, sessions
# 保留原有的认证和用户管理接口
from app.api.v1.endpoints import auth, users

api_router = APIRouter()

# 健康检查接口（根路径）
api_router.include_router(health.router, tags=["健康检查"])

# 对话接口（根路径）
api_router.include_router(chat.router, tags=["对话"])

# 文档管理接口（根路径）
api_router.include_router(documents.router, tags=["文档管理"])

# 会话信息接口（根路径）
api_router.include_router(sessions.router, tags=["会话管理"])

# 保留原有的认证接口（带前缀）
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])

# 保留原有的用户管理接口（带前缀）
api_router.include_router(users.router, prefix="/users", tags=["用户管理"])