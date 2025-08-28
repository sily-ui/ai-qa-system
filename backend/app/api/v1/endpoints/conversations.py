from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.core.database import get_db
from app.models.user import User
from app.schemas.conversation import (
    ConversationCreate,
    ConversationUpdate,
    ConversationResponse,
    ConversationDetail,
    ConversationList
)
from app.schemas.common import ResponseModel, PaginationParams
from app.api.v1.endpoints.auth import get_current_active_user
from app.services.chat_service import ChatService

router = APIRouter()


@router.post("/", response_model=ResponseModel)
async def create_conversation(
    conversation_data: ConversationCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """创建新对话"""
    chat_service = ChatService(db)
    conversation = await chat_service.get_or_create_conversation(
        user_id=current_user.id,
        title=conversation_data.title
    )
    
    return ResponseModel(
        success=True,
        message="对话创建成功",
        data={
            "conversation_id": conversation.id,
            "title": conversation.title
        }
    )


@router.get("/", response_model=ConversationList)
async def get_conversations(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页大小"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户对话列表"""
    chat_service = ChatService(db)
    
    offset = (page - 1) * size
    conversations = await chat_service.get_user_conversations(
        user_id=current_user.id,
        limit=size,
        offset=offset
    )
    
    # 获取总数（简化实现）
    all_conversations = await chat_service.get_user_conversations(
        user_id=current_user.id,
        limit=1000  # 假设不会超过1000个对话
    )
    total = len(all_conversations)
    
    # 转换为响应模型
    conversation_responses = []
    for conv in conversations:
        conv_response = ConversationResponse(
            id=conv.id,
            title=conv.title,
            description=conv.description,
            user_id=conv.user_id,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            message_count=conv.message_count,
            last_message_time=conv.last_message_time
        )
        conversation_responses.append(conv_response)
    
    return ConversationList(
        conversations=conversation_responses,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size
    )


@router.get("/{conversation_id}", response_model=ResponseModel)
async def get_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """获取对话详情"""
    chat_service = ChatService(db)
    
    # 获取对话
    conversation = await chat_service.get_or_create_conversation(
        user_id=current_user.id,
        conversation_id=conversation_id
    )
    
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="对话不存在"
        )
    
    # 获取对话消息
    messages = await chat_service.get_conversation_messages(
        conversation_id=conversation_id,
        user_id=current_user.id
    )
    
    return ResponseModel(
        success=True,
        message="获取对话详情成功",
        data={
            "conversation": {
                "id": conversation.id,
                "title": conversation.title,
                "description": conversation.description,
                "created_at": conversation.created_at.isoformat(),
                "updated_at": conversation.updated_at.isoformat()
            },
            "messages": [
                {
                    "id": msg.id,
                    "content": msg.content,
                    "message_type": msg.message_type.value,
                    "role": msg.role.value,
                    "file_url": msg.file_url,
                    "file_name": msg.file_name,
                    "created_at": msg.created_at.isoformat()
                }
                for msg in messages
            ]
        }
    )


@router.put("/{conversation_id}", response_model=ResponseModel)
async def update_conversation(
    conversation_id: int,
    conversation_update: ConversationUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """更新对话信息"""
    chat_service = ChatService(db)
    
    if conversation_update.title:
        conversation = await chat_service.update_conversation_title(
            conversation_id=conversation_id,
            user_id=current_user.id,
            title=conversation_update.title
        )
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="对话不存在"
            )
        
        return ResponseModel(
            success=True,
            message="对话更新成功",
            data={
                "conversation_id": conversation.id,
                "title": conversation.title
            }
        )
    
    return ResponseModel(
        success=True,
        message="没有需要更新的内容"
    )


@router.delete("/{conversation_id}", response_model=ResponseModel)
async def delete_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """删除对话"""
    chat_service = ChatService(db)
    
    success = await chat_service.delete_conversation(
        conversation_id=conversation_id,
        user_id=current_user.id
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="对话不存在"
        )
    
    return ResponseModel(
        success=True,
        message="对话删除成功"
    )


@router.get("/{conversation_id}/messages", response_model=ResponseModel)
async def get_conversation_messages(
    conversation_id: int,
    limit: int = Query(50, ge=1, le=100, description="消息数量限制"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """获取对话消息"""
    chat_service = ChatService(db)
    
    messages = await chat_service.get_conversation_messages(
        conversation_id=conversation_id,
        user_id=current_user.id,
        limit=limit
    )
    
    return ResponseModel(
        success=True,
        message="获取消息成功",
        data={
            "messages": [
                {
                    "id": msg.id,
                    "content": msg.content,
                    "message_type": msg.message_type.value,
                    "role": msg.role.value,
                    "file_url": msg.file_url,
                    "file_name": msg.file_name,
                    "file_size": msg.file_size,
                    "created_at": msg.created_at.isoformat()
                }
                for msg in messages
            ],
            "total": len(messages)
        }
    )