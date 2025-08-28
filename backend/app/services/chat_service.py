from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import Optional, List, Tuple
import base64
import os
import uuid
from datetime import datetime

from app.models.conversation import Conversation
from app.models.message import Message, MessageType, MessageRole
from app.models.user import User
from app.core.config import settings


class ChatService:
    """聊天服务类"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_or_create_conversation(
        self, 
        user_id: int, 
        conversation_id: Optional[int] = None,
        title: str = "新对话"
    ) -> Conversation:
        """获取或创建对话"""
        if conversation_id:
            # 获取现有对话
            result = await self.db.execute(
                select(Conversation).where(
                    Conversation.id == conversation_id,
                    Conversation.user_id == user_id
                )
            )
            conversation = result.scalar_one_or_none()
            if conversation:
                return conversation
        
        # 创建新对话
        conversation = Conversation(
            title=title,
            user_id=user_id
        )
        self.db.add(conversation)
        await self.db.commit()
        await self.db.refresh(conversation)
        return conversation
    
    async def save_user_message(
        self,
        user_id: int,
        content: str,
        conversation_id: Optional[int] = None,
        message_type: str = "text",
        file_data: Optional[str] = None,
        file_name: Optional[str] = None
    ) -> Message:
        """保存用户消息"""
        # 获取或创建对话
        conversation = await self.get_or_create_conversation(
            user_id, conversation_id
        )
        
        # 处理文件上传
        file_url = None
        file_size = None
        if file_data and message_type == "image":
            file_url, file_size = await self._save_uploaded_file(
                file_data, file_name
            )
        
        # 创建消息
        message = Message(
            content=content,
            message_type=MessageType.IMAGE if message_type == "image" else MessageType.TEXT,
            role=MessageRole.USER,
            conversation_id=conversation.id,
            user_id=user_id,
            file_url=file_url,
            file_name=file_name,
            file_size=file_size
        )
        
        self.db.add(message)
        await self.db.commit()
        await self.db.refresh(message)
        return message
    
    async def save_ai_message(
        self,
        user_id: int,
        content: str,
        conversation_id: int
    ) -> Message:
        """保存AI响应消息"""
        message = Message(
            content=content,
            message_type=MessageType.TEXT,
            role=MessageRole.ASSISTANT,
            conversation_id=conversation_id,
            user_id=user_id
        )
        
        self.db.add(message)
        await self.db.commit()
        await self.db.refresh(message)
        return message
    
    async def get_conversation_messages(
        self, 
        conversation_id: int, 
        user_id: int,
        limit: int = 50
    ) -> List[Message]:
        """获取对话消息"""
        result = await self.db.execute(
            select(Message)
            .where(
                Message.conversation_id == conversation_id,
                Message.user_id == user_id
            )
            .order_by(Message.created_at)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_user_conversations(
        self, 
        user_id: int,
        limit: int = 20,
        offset: int = 0
    ) -> List[Conversation]:
        """获取用户对话列表"""
        result = await self.db.execute(
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(desc(Conversation.updated_at))
            .limit(limit)
            .offset(offset)
        )
        return result.scalars().all()
    
    async def delete_conversation(
        self, 
        conversation_id: int, 
        user_id: int
    ) -> bool:
        """删除对话"""
        result = await self.db.execute(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        )
        conversation = result.scalar_one_or_none()
        
        if conversation:
            await self.db.delete(conversation)
            await self.db.commit()
            return True
        return False
    
    async def update_conversation_title(
        self, 
        conversation_id: int, 
        user_id: int, 
        title: str
    ) -> Optional[Conversation]:
        """更新对话标题"""
        result = await self.db.execute(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        )
        conversation = result.scalar_one_or_none()
        
        if conversation:
            conversation.title = title
            await self.db.commit()
            await self.db.refresh(conversation)
            return conversation
        return None
    
    async def _save_uploaded_file(
        self, 
        file_data: str, 
        file_name: Optional[str] = None
    ) -> Tuple[str, int]:
        """保存上传的文件"""
        try:
            # 解码base64数据
            file_content = base64.b64decode(file_data)
            file_size = len(file_content)
            
            # 生成唯一文件名
            file_extension = ".jpg"  # 默认扩展名
            if file_name:
                _, ext = os.path.splitext(file_name)
                if ext:
                    file_extension = ext
            
            unique_filename = f"{uuid.uuid4()}{file_extension}"
            
            # 创建上传目录
            upload_dir = os.path.join(settings.UPLOAD_DIR, "images")
            os.makedirs(upload_dir, exist_ok=True)
            
            # 保存文件
            file_path = os.path.join(upload_dir, unique_filename)
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            # 返回相对URL和文件大小
            file_url = f"/static/uploads/images/{unique_filename}"
            return file_url, file_size
            
        except Exception as e:
            raise Exception(f"文件保存失败: {str(e)}")
    
    async def get_conversation_stats(self, user_id: int) -> dict:
        """获取用户对话统计信息"""
        # 对话总数
        conversations_result = await self.db.execute(
            select(Conversation).where(Conversation.user_id == user_id)
        )
        total_conversations = len(conversations_result.scalars().all())
        
        # 消息总数
        messages_result = await self.db.execute(
            select(Message).where(Message.user_id == user_id)
        )
        total_messages = len(messages_result.scalars().all())
        
        return {
            "total_conversations": total_conversations,
            "total_messages": total_messages
        }