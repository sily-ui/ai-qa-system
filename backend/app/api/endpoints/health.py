from fastapi import APIRouter
from datetime import datetime
from app.schemas.api_models import HealthResponse
from app.core.config import settings

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查接口
    
    检查API服务状态，返回服务状态、时间戳、版本和各组件状态
    """
    # 检查各组件状态
    components = {
        "chat_service": "healthy",
        "document_service": "healthy", 
        "database": "healthy",
        "file_storage": "healthy"
    }
    
    # TODO: 实际的组件健康检查逻辑
    # 这里可以添加真实的数据库连接检查、文件系统检查等
    
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
        version="1.0.0",
        components=components
    )