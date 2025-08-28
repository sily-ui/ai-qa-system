from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.message import MessageType, MessageRole
from .user import UserProfile


class MessageBase(BaseModel):
    """消息基础模式"""
    content: str = Field(..., description="消息内容")
    message_type: MessageType = Field(default=MessageType.TEXT, description="消息类型")
    role: MessageRole = Field(default=MessageRole.USER, description="消息角色")


class MessageCreate(MessageBase):
    """创建消息模式"""
    conversation_id: int = Field(..., description="对话ID")
    file_url: Optional[str] = Field(None, description="文件URL")
    file_name: Optional[str] = Field(None, description="文件名")
    file_size: Optional[int] = Field(None, description="文件大小")
    metadata: Optional[Dict[str, Any]] = Field(None, description="元数据")


class MessageSend(BaseModel):
    """发送消息模式"""
    content: str = Field(..., description="消息内容")
    conversation_id: Optional[int] = Field(None, description="对话ID，如果为空则创建新对话")
    message_type: MessageType = Field(default=MessageType.TEXT, description="消息类型")
    metadata: Optional[Dict[str, Any]] = Field(None, description="元数据")


class MessageUpdate(BaseModel):
    """更新消息模式"""
    content: Optional[str] = Field(None, description="消息内容")
    metadata: Optional[Dict[str, Any]] = Field(None, description="元数据")


class MessageResponse(MessageBase):
    """消息响应模式"""
    id: int
    conversation_id: int
    user_id: int
    file_url: Optional[str] = None
    file_name: Optional[str] = None
    file_size: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class MessageDetail(MessageResponse):
    """消息详情模式"""
    user: UserProfile
    
    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    """聊天消息模式（WebSocket使用）"""
    type: str = Field(..., description="消息类型：message, image, system")
    content: str = Field(..., description="消息内容")
    conversation_id: Optional[int] = Field(None, description="对话ID")
    file_data: Optional[str] = Field(None, description="文件数据（base64编码）")
    file_name: Optional[str] = Field(None, description="文件名")
    timestamp: Optional[datetime] = Field(None, description="时间戳")


class ChatResponse(BaseModel):
    """聊天响应模式（WebSocket使用）"""
    type: str = Field(..., description="响应类型：message, error, system")
    content: str = Field(..., description="响应内容")
    message_id: Optional[int] = Field(None, description="消息ID")
    conversation_id: Optional[int] = Field(None, description="对话ID")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="时间戳")
    metadata: Optional[Dict[str, Any]] = Field(None, description="元数据")