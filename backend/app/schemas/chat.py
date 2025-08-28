#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话相关的数据模型
"""

from datetime import datetime
from typing import List, Optional, Union
from pydantic import BaseModel, Field, validator


class ChatMessage(BaseModel):
    """聊天消息模型"""
    role: str = Field(..., description="消息角色：user或assistant")
    content: str = Field(..., description="消息内容")
    timestamp: Optional[datetime] = Field(default_factory=datetime.now, description="时间戳")
    
    @validator('role')
    def validate_role(cls, v):
        if v not in ['user', 'assistant', 'system']:
            raise ValueError('role must be user, assistant, or system')
        return v


class ChatRequest(BaseModel):
    """对话请求模型"""
    message: Optional[str] = Field(None, description="单条消息内容")
    messages: Optional[List[Union[ChatMessage, dict]]] = Field(None, description="多轮对话消息列表")
    session_id: Optional[str] = Field(None, description="会话ID")
    stream: bool = Field(False, description="是否流式输出")
    
    @validator('messages')
    def validate_messages(cls, v, values):
        # 确保message和messages不能同时为空
        if not v and not values.get('message'):
            raise ValueError('message or messages must be provided')
        # 确保message和messages不能同时提供
        if v and values.get('message'):
            raise ValueError('cannot provide both message and messages')
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "message": "你好，请介绍一下学校的课程安排",
                "session_id": "session_123",
                "stream": False
            }
        }


class ChatResponse(BaseModel):
    """对话响应模型"""
    response: str = Field(..., description="AI回复内容")
    session_id: str = Field(..., description="会话ID")
    timestamp: datetime = Field(default_factory=datetime.now, description="响应时间戳")
    
    class Config:
        schema_extra = {
            "example": {
                "response": "您好！关于课程安排，新生入学后会有详细的课程表发放...",
                "session_id": "session_123",
                "timestamp": "2024-01-20T10:30:00"
            }
        }


class SessionInfo(BaseModel):
    """会话信息模型"""
    session_id: str = Field(..., description="会话ID")
    created_at: datetime = Field(..., description="创建时间")
    last_activity: datetime = Field(..., description="最后活动时间")
    message_count: int = Field(..., description="消息数量")
    
    class Config:
        schema_extra = {
            "example": {
                "session_id": "session_123",
                "created_at": "2024-01-20T10:00:00",
                "last_activity": "2024-01-20T10:30:00",
                "message_count": 6
            }
        }