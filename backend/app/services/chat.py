#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话服务模块
处理对话逻辑和AI回复生成
"""

import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional, AsyncGenerator
from app.schemas.chat import ChatMessage, ChatRequest, ChatResponse


class ChatService:
    """对话服务类"""
    
    def __init__(self, db=None):
        # 数据库会话
        self.db = db
        # 模拟会话存储
        self.sessions: Dict[str, List[ChatMessage]] = {}
        
    async def process_chat(self, request: ChatRequest) -> ChatResponse:
        """处理对话请求"""
        # 生成会话ID（如果没有提供）
        session_id = request.session_id or str(uuid.uuid4())
        
        # 获取或创建会话历史
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        
        # 处理消息
        if request.message:
            # 单条消息模式
            user_message = ChatMessage(
                role="user",
                content=request.message,
                timestamp=datetime.now()
            )
            self.sessions[session_id].append(user_message)
            
            # 生成AI回复
            ai_response = await self._generate_ai_response(request.message, session_id)
            
        elif request.messages:
            # 多轮对话模式
            # 添加新消息到会话历史
            for msg in request.messages:
                if isinstance(msg, dict):
                    chat_msg = ChatMessage(
                        role=msg["role"],
                        content=msg["content"],
                        timestamp=datetime.now()
                    )
                else:
                    chat_msg = msg
                self.sessions[session_id].append(chat_msg)
            
            # 获取最后一条用户消息
            last_user_message = None
            for msg in reversed(self.sessions[session_id]):
                if msg.role == "user":
                    last_user_message = msg.content
                    break
            
            # 生成AI回复
            ai_response = await self._generate_ai_response(
                last_user_message or "继续对话", 
                session_id
            )
        else:
            raise ValueError("必须提供message或messages")
        
        # 保存AI回复到会话历史
        ai_message = ChatMessage(
            role="assistant",
            content=ai_response,
            timestamp=datetime.now()
        )
        self.sessions[session_id].append(ai_message)
        
        return ChatResponse(
            response=ai_response,
            session_id=session_id,
            timestamp=datetime.now()
        )
    
    async def process_stream_chat(self, request: ChatRequest) -> AsyncGenerator[str, None]:
        """处理流式对话请求"""
        # 生成会话ID（如果没有提供）
        session_id = request.session_id or str(uuid.uuid4())
        
        # 获取或创建会话历史
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        
        # 处理消息
        if request.message:
            user_message = ChatMessage(
                role="user",
                content=request.message,
                timestamp=datetime.now()
            )
            self.sessions[session_id].append(user_message)
            query = request.message
        elif request.messages:
            # 添加新消息到会话历史
            for msg in request.messages:
                if isinstance(msg, dict):
                    chat_msg = ChatMessage(
                        role=msg["role"],
                        content=msg["content"],
                        timestamp=datetime.now()
                    )
                else:
                    chat_msg = msg
                self.sessions[session_id].append(chat_msg)
            
            # 获取最后一条用户消息
            query = None
            for msg in reversed(self.sessions[session_id]):
                if msg.role == "user":
                    query = msg.content
                    break
            query = query or "继续对话"
        else:
            raise ValueError("必须提供message或messages")
        
        # 生成流式回复
        full_response = ""
        async for chunk in self._generate_stream_response(query, session_id):
            full_response += chunk
            yield f"data: {chunk}\n\n"
        
        # 保存完整回复到会话历史
        ai_message = ChatMessage(
            role="assistant",
            content=full_response,
            timestamp=datetime.now()
        )
        self.sessions[session_id].append(ai_message)
        
        # 发送结束标记
        yield "data: [DONE]\n\n"
    
    async def _generate_ai_response(self, user_message: str, session_id: str) -> str:
        """生成AI回复（模拟）"""
        # 这里是模拟的AI回复逻辑
        # 在实际应用中，这里会调用真正的AI模型
        
        responses = {
            "你好": "您好！我是新生信息问答助手，很高兴为您服务。请问有什么可以帮助您的吗？",
            "课程安排": "关于课程安排，新生入学后会有详细的课程表发放。一般包括：\n1. 专业核心课程\n2. 通识教育课程\n3. 实践课程\n4. 选修课程\n\n具体的课程时间安排请关注学院通知。",
            "宿舍": "关于宿舍安排：\n1. 新生宿舍一般为4人间或6人间\n2. 宿舍内配备基本家具和网络\n3. 宿舍分配会在入学前通知\n4. 如有特殊需求可联系宿管办",
            "食堂": "学校食堂信息：\n1. 校内有多个食堂供选择\n2. 提供多样化餐饮选择\n3. 支持校园卡和移动支付\n4. 营业时间：早餐6:30-9:00，午餐11:00-14:00，晚餐17:00-20:00",
            "图书馆": "图书馆使用指南：\n1. 开放时间：周一至周日8:00-22:00\n2. 需要校园卡进入\n3. 提供自习室、阅览室、电子阅览室\n4. 可在线预约座位和借阅图书"
        }
        
        # 简单的关键词匹配
        for keyword, response in responses.items():
            if keyword in user_message:
                return response
        
        # 默认回复
        return f"感谢您的提问：\"{user_message}\"。我是新生信息问答助手，目前我可以为您提供关于课程安排、宿舍、食堂、图书馆等方面的信息。如果您有其他问题，请具体描述，我会尽力为您解答。"
    
    async def _generate_stream_response(self, user_message: str, session_id: str) -> AsyncGenerator[str, None]:
        """生成流式回复（模拟）"""
        import asyncio
        
        # 获取完整回复
        full_response = await self._generate_ai_response(user_message, session_id)
        
        # 模拟流式输出
        words = full_response.split()
        for i, word in enumerate(words):
            if i == 0:
                yield word
            else:
                yield f" {word}"
            await asyncio.sleep(0.1)  # 模拟生成延迟
    
    def get_session_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        """获取会话信息"""
        if session_id not in self.sessions:
            return None
        
        messages = self.sessions[session_id]
        if not messages:
            return None
        
        return {
            "session_id": session_id,
            "created_at": messages[0].timestamp,
            "last_activity": messages[-1].timestamp,
            "message_count": len(messages),
            "messages": messages
        }
    
    def get_all_sessions(self) -> List[str]:
        """获取所有会话ID"""
        return list(self.sessions.keys())
    
    async def get_or_create_conversation(self, user_id: int, title: str = None):
        """获取或创建对话（模拟）"""
        # 这里应该是数据库操作，目前返回模拟对象
        class MockConversation:
            def __init__(self, id, user_id, title):
                self.id = id
                self.user_id = user_id
                self.title = title
        
        return MockConversation(id=1, user_id=user_id, title=title or "新对话")
    
    async def add_message(self, conversation_id: int, role: str, content: str):
        """添加消息（模拟）"""
        # 这里应该是数据库操作，目前返回模拟对象
        class MockMessage:
            def __init__(self, id, conversation_id, role, content):
                self.id = id
                self.conversation_id = conversation_id
                self.role = role
                self.content = content
                self.created_at = datetime.now()
        
        return MockMessage(id=1, conversation_id=conversation_id, role=role, content=content)
    
    async def get_conversation_messages(self, conversation_id: int):
        """获取对话消息（模拟）"""
        # 这里应该是数据库操作，目前返回空列表
        return []
    
    async def save_message(self, conversation_id: int, user_id: int, content: str, role: str):
        """保存消息（模拟）"""
        # 这里应该是数据库操作，目前返回模拟对象
        class MockMessage:
            def __init__(self, id, conversation_id, user_id, content, role):
                self.id = id
                self.conversation_id = conversation_id
                self.user_id = user_id
                self.content = content
                self.role = role
                self.created_at = datetime.now()
        
        return MockMessage(id=1, conversation_id=conversation_id, user_id=user_id, content=content, role=role)


# 全局服务实例
chat_service = ChatService()