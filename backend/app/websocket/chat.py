from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from typing import Dict, List
import json
import asyncio
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_user_id_from_token
from app.services.chat_service import ChatService
from app.schemas.message import ChatMessage, ChatResponse
from sqlalchemy.ext.asyncio import AsyncSession

websocket_router = APIRouter()

# 存储活跃的WebSocket连接
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int):
        await websocket.accept()
        self.active_connections[user_id] = websocket
    
    def disconnect(self, user_id: int):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
    
    async def send_personal_message(self, message: str, user_id: int):
        if user_id in self.active_connections:
            websocket = self.active_connections[user_id]
            await websocket.send_text(message)
    
    async def send_personal_json(self, data: dict, user_id: int):
        if user_id in self.active_connections:
            websocket = self.active_connections[user_id]
            await websocket.send_json(data)

manager = ConnectionManager()


async def get_current_user_websocket(websocket: WebSocket, token: str = None):
    """从WebSocket获取当前用户"""
    if not token:
        await websocket.close(code=4001, reason="Missing token")
        return None
    
    try:
        user_id = get_user_id_from_token(token)
        return user_id
    except HTTPException:
        await websocket.close(code=4001, reason="Invalid token")
        return None


@websocket_router.websocket("/ws/chat")
async def websocket_chat_endpoint(
    websocket: WebSocket,
    token: str = None,
    db: AsyncSession = Depends(get_db)
):
    """WebSocket聊天端点"""
    user_id = await get_current_user_websocket(websocket, token)
    if not user_id:
        return
    
    await manager.connect(websocket, user_id)
    chat_service = ChatService(db)
    
    try:
        # 发送连接成功消息
        await manager.send_personal_json({
            "type": "system",
            "content": "连接成功，可以开始对话了！",
            "timestamp": datetime.utcnow().isoformat()
        }, user_id)
        
        while True:
            # 接收消息
            data = await websocket.receive_text()
            
            try:
                message_data = json.loads(data)
                chat_message = ChatMessage(**message_data)
                
                # 处理用户消息
                await handle_user_message(chat_message, user_id, chat_service)
                
            except json.JSONDecodeError:
                await manager.send_personal_json({
                    "type": "error",
                    "content": "消息格式错误",
                    "timestamp": datetime.utcnow().isoformat()
                }, user_id)
            except Exception as e:
                await manager.send_personal_json({
                    "type": "error",
                    "content": f"处理消息时出错: {str(e)}",
                    "timestamp": datetime.utcnow().isoformat()
                }, user_id)
                
    except WebSocketDisconnect:
        manager.disconnect(user_id)
        print(f"User {user_id} disconnected")
    except Exception as e:
        print(f"WebSocket error for user {user_id}: {e}")
        manager.disconnect(user_id)


async def handle_user_message(
    chat_message: ChatMessage,
    user_id: int,
    chat_service: ChatService
):
    """处理用户消息"""
    try:
        # 保存用户消息
        user_message = await chat_service.save_user_message(
            user_id=user_id,
            content=chat_message.content,
            conversation_id=chat_message.conversation_id,
            message_type=chat_message.type,
            file_data=chat_message.file_data,
            file_name=chat_message.file_name
        )
        
        # 发送用户消息确认
        await manager.send_personal_json({
            "type": "message_saved",
            "content": "消息已保存",
            "message_id": user_message.id,
            "conversation_id": user_message.conversation_id,
            "timestamp": user_message.created_at.isoformat()
        }, user_id)
        
        # 生成AI响应（这里是预留接口，后续集成LangChain）
        ai_response = await generate_ai_response(
            chat_message.content,
            user_message.conversation_id,
            chat_message.type
        )
        
        # 保存AI响应
        ai_message = await chat_service.save_ai_message(
            user_id=user_id,
            content=ai_response,
            conversation_id=user_message.conversation_id
        )
        
        # 发送AI响应
        await manager.send_personal_json({
            "type": "ai_response",
            "content": ai_response,
            "message_id": ai_message.id,
            "conversation_id": ai_message.conversation_id,
            "timestamp": ai_message.created_at.isoformat()
        }, user_id)
        
    except Exception as e:
        await manager.send_personal_json({
            "type": "error",
            "content": f"处理消息失败: {str(e)}",
            "timestamp": datetime.utcnow().isoformat()
        }, user_id)


async def generate_ai_response(content: str, conversation_id: int, message_type: str) -> str:
    """生成AI响应（LangChain集成预留接口）"""
    # TODO: 这里将集成LangChain模型
    # 目前返回模拟响应
    
    if message_type == "image":
        return "我看到了您发送的图片。这是一个很有趣的图像！请问您想了解关于这张图片的什么信息？"
    
    # 简单的文本响应逻辑
    if "你好" in content or "hello" in content.lower():
        return "您好！我是AI助手，很高兴为您服务。请问有什么可以帮助您的吗？"
    elif "谢谢" in content or "thank" in content.lower():
        return "不客气！如果您还有其他问题，随时可以问我。"
    elif "再见" in content or "bye" in content.lower():
        return "再见！期待下次与您的对话。"
    else:
        return f"我理解您说的是：{content}。这是一个很好的问题，让我为您详细解答..."


# 获取在线用户数量的API端点
@websocket_router.get("/ws/stats")
async def get_websocket_stats():
    """获取WebSocket统计信息"""
    return {
        "active_connections": len(manager.active_connections),
        "connected_users": list(manager.active_connections.keys())
    }