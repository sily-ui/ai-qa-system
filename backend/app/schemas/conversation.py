from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from .message import MessageResponse
from .user import UserProfile


class ConversationBase(BaseModel):
    """对话基础模式"""
    title: str = Field(..., min_length=1, max_length=200, description="对话标题")
    description: Optional[str] = Field(None, description="对话描述")


class ConversationCreate(ConversationBase):
    """创建对话模式"""
    pass


class ConversationUpdate(BaseModel):
    """更新对话模式"""
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="对话标题")
    description: Optional[str] = Field(None, description="对话描述")


class ConversationResponse(ConversationBase):
    """对话响应模式"""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    message_count: int = 0
    last_message_time: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ConversationDetail(ConversationResponse):
    """对话详情模式"""
    user: UserProfile
    messages: List[MessageResponse] = []
    
    class Config:
        from_attributes = True


class ConversationList(BaseModel):
    """对话列表模式"""
    conversations: List[ConversationResponse]
    total: int
    page: int
    size: int
    pages: int