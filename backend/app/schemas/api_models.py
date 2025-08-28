from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class ChatMessage(BaseModel):
    """聊天消息模型"""
    role: str = Field(..., description="消息角色：user或assistant")
    content: str = Field(..., description="消息内容")


class ChatRequest(BaseModel):
    """对话请求模型"""
    message: Optional[str] = Field(None, description="用户消息（单条消息模式）")
    messages: Optional[List[ChatMessage]] = Field(None, description="多轮对话消息列表")
    session_id: Optional[str] = Field(None, description="会话ID，用于维持对话上下文")
    stream: bool = Field(default=False, description="是否使用流式响应")
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "你好，请介绍一下学校的课程安排",
                "session_id": "session_123",
                "stream": False
            }
        }


class ChatResponse(BaseModel):
    """对话响应模型"""
    response: str = Field(..., description="AI回复消息")
    session_id: str = Field(..., description="会话ID")
    timestamp: datetime = Field(..., description="响应时间戳")
    sources: Optional[List[Dict[str, Any]]] = Field(None, description="参考来源")
    context_used: Optional[bool] = Field(None, description="是否使用了上下文")
    
    class Config:
        json_schema_extra = {
            "example": {
                "response": "学校的课程安排包括...",
                "session_id": "session_123",
                "timestamp": "2024-01-20T10:30:00Z",
                "sources": [{"title": "课程手册", "page": 1}],
                "context_used": True
            }
        }


class DocumentUploadRequest(BaseModel):
    """文档上传请求模型"""
    filename: Optional[str] = Field(None, description="文件名")
    category: Optional[str] = Field("其他", description="文档类别")
    content: Optional[str] = Field(None, description="文本内容（直接上传文本时）")
    title: Optional[str] = Field(None, description="文档标题")
    description: Optional[str] = Field(None, description="文档描述")
    
    class Config:
        json_schema_extra = {
            "example": {
                "filename": "新生手册.pdf",
                "category": "入学指南",
                "title": "2024年新生入学手册",
                "description": "包含入学流程、课程安排等信息"
            }
        }


class DocumentSearchRequest(BaseModel):
    """文档搜索请求模型"""
    query: str = Field(..., description="搜索查询")
    category: Optional[str] = Field(None, description="文档类别过滤")
    top_k: int = Field(default=5, ge=1, le=20, description="返回结果数量")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "课程安排",
                "category": "入学指南",
                "top_k": 5
            }
        }


class DocumentSearchResult(BaseModel):
    """文档搜索结果"""
    title: str = Field(..., description="文档标题")
    content: str = Field(..., description="相关内容片段")
    category: str = Field(..., description="文档类别")
    score: float = Field(..., description="相关性得分")
    metadata: Optional[Dict[str, Any]] = Field(None, description="文档元数据")


class DocumentSearchResponse(BaseModel):
    """文档搜索响应"""
    results: List[DocumentSearchResult] = Field(..., description="搜索结果列表")
    total: int = Field(..., description="总结果数")
    query: str = Field(..., description="搜索查询")
    timestamp: datetime = Field(..., description="搜索时间")


class HealthResponse(BaseModel):
    """健康检查响应模型"""
    status: str = Field(..., description="服务状态")
    timestamp: datetime = Field(..., description="检查时间")
    version: str = Field(..., description="API版本")
    components: Dict[str, str] = Field(..., description="各组件状态")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": "2024-01-20T10:30:00Z",
                "version": "1.0.0",
                "components": {
                    "chat_service": "healthy",
                    "document_service": "healthy",
                    "database": "healthy"
                }
            }
        }


class SessionInfo(BaseModel):
    """会话信息模型"""
    session_id: str = Field(..., description="会话ID")
    created_at: datetime = Field(..., description="创建时间")
    last_activity: datetime = Field(..., description="最后活动时间")
    message_count: int = Field(..., description="消息数量")
    context_length: int = Field(..., description="上下文长度")
    metadata: Optional[Dict[str, Any]] = Field(None, description="会话元数据")


class DocumentSummaryResponse(BaseModel):
    """文档摘要响应"""
    total_documents: int = Field(..., description="文档总数")
    categories: Dict[str, int] = Field(..., description="各类别文档数量")
    total_size: int = Field(..., description="总文档大小（字节）")
    last_updated: datetime = Field(..., description="最后更新时间")


class ErrorResponse(BaseModel):
    """标准错误响应"""
    error: str = Field(..., description="错误类型")
    message: str = Field(..., description="错误消息")
    detail: Optional[str] = Field(None, description="错误详情")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="错误时间")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "validation_error",
                "message": "请求参数验证失败",
                "detail": "message和messages参数不能同时提供",
                "timestamp": "2024-01-20T10:30:00Z"
            }
        }


class AddTextDocumentRequest(BaseModel):
    """添加文本文档请求"""
    title: str = Field(..., description="文档标题")
    content: str = Field(..., description="文档内容")
    category: Optional[str] = Field("其他", description="文档类别")
    description: Optional[str] = Field(None, description="文档描述")
    metadata: Optional[Dict[str, Any]] = Field(None, description="文档元数据")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "学校简介",
                "content": "我校创建于1950年，是一所综合性大学...",
                "category": "学校介绍",
                "description": "学校基本信息介绍"
            }
        }


class DocumentUploadResponse(BaseModel):
    """文档上传响应"""
    document_id: str = Field(..., description="文档ID")
    filename: str = Field(..., description="文件名")
    title: Optional[str] = Field(None, description="文档标题")
    category: str = Field(..., description="文档类别")
    size: int = Field(..., description="文档大小")
    upload_time: datetime = Field(..., description="上传时间")
    status: str = Field(..., description="处理状态")
    
    class Config:
        json_schema_extra = {
            "example": {
                "document_id": "doc_123456",
                "filename": "新生手册.pdf",
                "title": "2024年新生入学手册",
                "category": "入学指南",
                "size": 1024000,
                "upload_time": "2024-01-20T10:30:00Z",
                "status": "processed"
            }
        }