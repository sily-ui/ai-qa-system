from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from enum import Enum as PyEnum
from app.core.database import Base


class MessageType(PyEnum):
    """消息类型枚举"""
    TEXT = "text"
    IMAGE = "image"
    SYSTEM = "system"


class MessageRole(PyEnum):
    """消息角色枚举"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Message(Base):
    """消息模型"""
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    message_type = Column(Enum(MessageType), default=MessageType.TEXT, nullable=False)
    role = Column(Enum(MessageRole), default=MessageRole.USER, nullable=False)
    
    # 文件相关字段
    file_url = Column(String(500), nullable=True)  # 图片或文件URL
    file_name = Column(String(255), nullable=True)  # 原始文件名
    file_size = Column(Integer, nullable=True)  # 文件大小（字节）
    
    # 元数据
    extra_data = Column(JSON, nullable=True)  # 存储额外的元数据
    
    # 外键关系
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # 关联关系
    conversation = relationship("Conversation", back_populates="messages")
    user = relationship("User", back_populates="messages")
    
    def __repr__(self):
        return f"<Message(id={self.id}, type={self.message_type}, role={self.role}, conversation_id={self.conversation_id})>"
    
    @property
    def is_image(self):
        """是否为图片消息"""
        return self.message_type == MessageType.IMAGE
    
    @property
    def is_from_user(self):
        """是否来自用户"""
        return self.role == MessageRole.USER
    
    @property
    def is_from_assistant(self):
        """是否来自助手"""
        return self.role == MessageRole.ASSISTANT